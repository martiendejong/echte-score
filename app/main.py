"""Echte Score: lokale applicatie (FastAPI + Jinja2 + SQLite).

Starten: python -m uvicorn app.main:app --host 127.0.0.1 --port 8793   (of run.bat)
Openbaar: overzicht, bedrijfsprofielen, sectoren, vergelijken, Open Dossier-register, methode, API, meldingen.
Beheer (alleen vanaf 127.0.0.1): /admin
"""
import html as _html, json, os, re, sys, time
from collections import defaultdict
from datetime import datetime

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)

import markdown
from fastapi import FastAPI, Form, HTTPException, Query, Request, UploadFile, File
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

import build                      # bestaande profielweergave hergebruiken
from audit import report as areport, engine as aengine, tests as atests
from audit.criteria import applicable, LEVELS, BY_ID
from . import db, store

APP = os.path.dirname(os.path.abspath(__file__))
app = FastAPI(title="Echte Score", docs_url=None, redoc_url=None, openapi_url=None)

# --------------------------------------------------------------------- stijl en templates
EXTRA_CSS = """
.top{background:var(--card);border-bottom:1px solid var(--line)}
.top .in{max-width:960px;margin:0 auto;padding:12px 16px;display:flex;gap:18px;align-items:center;flex-wrap:wrap}
.top a{text-decoration:none;color:var(--ink);font-weight:600;font-size:.95rem}.top a.brand{font-size:1.1rem;color:var(--accent)}
.top a:hover,.top a.on{color:var(--accent)}.top form{margin-left:auto;display:flex;gap:6px}
input,select,textarea,button{font:inherit;color:var(--ink);background:var(--card);border:1px solid var(--line);border-radius:8px;padding:8px 10px}
textarea{width:100%;min-height:110px}input[type=text],input[type=email],input[type=search],select{max-width:100%}
button,.btn{background:var(--accent);color:#fff;border:0;cursor:pointer;font-weight:600;text-decoration:none;display:inline-block;padding:8px 14px;border-radius:8px}
button.sec,.btn.sec{background:var(--accent-soft);color:var(--accent)}button.dng{background:var(--bad)}
label{display:block;font-weight:600;margin:12px 0 4px}.row2{display:flex;gap:12px;flex-wrap:wrap;align-items:end}
.filters{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin:10px 0}.chips a{display:inline-block;padding:3px 12px;border-radius:99px;background:var(--accent-soft);color:var(--accent);text-decoration:none;font-size:.85rem;font-weight:600;margin:2px 4px 2px 0}
.chips a.on{background:var(--accent);color:#fff}
.flash{background:var(--good-soft);color:var(--good);border-radius:10px;padding:10px 14px;margin:12px 0;font-weight:600}.flash.err{background:var(--bad-soft);color:var(--bad)}
.idx2{display:grid;grid-template-columns:24px 28px minmax(0,1.4fr) minmax(0,2fr) 90px;gap:12px;align-items:center;padding:12px 0;border-bottom:1px solid var(--line)}
@media(max-width:640px){.idx2{grid-template-columns:24px 26px 1fr 70px}.idx2 .bars{grid-column:3/5;order:5}}
.idx2 a.nm{color:inherit;text-decoration:none;font-weight:700}.idx2 a.nm:hover{color:var(--accent)}
.idx2 .big{font-size:1.4rem;font-weight:700;text-align:right}
table.cmpt td,table.cmpt th{padding:9px 10px}.muted{color:var(--muted)}pre.log{background:var(--track);padding:10px;border-radius:8px;overflow:auto;font-size:.8rem}
.md table{width:100%}.md h2{margin-top:1.8em}.md code{background:var(--track);padding:1px 5px;border-radius:5px}.md pre{background:var(--track);padding:10px;border-radius:8px;overflow:auto}
.crit td:last-child{width:42%}.crit textarea{width:100%;min-width:240px}
.toolbar{display:flex;gap:8px;flex-wrap:wrap;margin:8px 0}.inline{display:inline}
"""

def write_css():
    os.makedirs(os.path.join(APP, "static"), exist_ok=True)
    open(os.path.join(APP, "static", "style.css"), "w", encoding="utf-8").write(areport.css() + EXTRA_CSS)

write_css()
app.mount("/static", StaticFiles(directory=os.path.join(APP, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(APP, "templates"))

def nl(v, n=1):
    return "n.v.t." if v is None else f"{v:.{n}f}".replace(".", ",")
templates.env.filters["nl"] = nl
templates.env.globals.update(sector_name=store.sector_name, SECTORS=store.SECTORS, KINDS=db.KINDS, STATUSES=db.STATUSES)

def render(request, tpl, http_status=200, **ctx):
    ctx.setdefault("path", request.url.path)
    ctx.setdefault("is_local", is_local(request))
    return templates.TemplateResponse(request, tpl, ctx, status_code=http_status)

def is_local(request):
    return (request.client.host if request.client else "") in ("127.0.0.1", "::1", "localhost", "testclient")

def local_only(request):
    if not is_local(request):
        raise HTTPException(403, "Beheer is alleen lokaal beschikbaar.")
    if request.method == "POST":
        origin = request.headers.get("origin") or request.headers.get("referer") or ""
        if origin and not re.match(r"https?://(127\.0\.0\.1|localhost|\[::1\]|testserver)(:\d+)?(/|$)", origin):
            raise HTTPException(403, "Ongeldige herkomst.")

# --------------------------------------------------------------------- hergebruik van de bestaande pagina's
def page_body(doc):
    """Haal de inhoud uit een volledig gegenereerde pagina en maak de links geschikt voor de applicatie."""
    m = re.search(r"<body>(.*)</body>", doc, re.S)
    body = m.group(1) if m else doc
    body = re.sub(r'^\s*<div class="wrap">', "", body)
    body = re.sub(r"</div>\s*$", "", body)
    body = body.replace('href="index.html"', 'href="/"').replace('href="../index.html"', 'href="/register"')
    body = re.sub(r'href="\.\./register/rapporten/([a-z0-9-]+)\.html"', r'href="/register/\1"', body)
    body = re.sub(r'href="\.\./profielen/([a-z0-9-]+)\.html"', r'href="/bedrijf/\1"', body)
    body = re.sub(r'href="rapporten/([a-z0-9-]+)\.html"', r'href="/register/\1"', body)
    return body

# --------------------------------------------------------------------- openbare pagina's
def list_items(q="", sector="", sort="echt"):
    items = store.ranked()
    if q:
        ql = q.lower()
        items = [c for c in items if ql in c["company"].lower() or ql in c["sector"].lower() or ql in c["slug"]]
    if sector:
        items = [c for c in items if c["sector_key"] == sector]
    key = {"echt": lambda c: -c["score"]["final10"], "online": lambda c: -(c["score"]["naive10"] or 0),
           "verschil": lambda c: (c["score"]["final10"] - (c["score"]["naive10"] or 0)), "naam": lambda c: c["company"].lower(),
           "zekerheid": lambda c: ["hoog", "middel", "laag"].index(c["score"]["zekerheid"])}.get(sort, lambda c: -c["score"]["final10"])
    return sorted(items, key=key)

@app.get("/", response_class=HTMLResponse)
def index(request: Request, q: str = "", sector: str = "", sort: str = "echt"):
    items = list_items(q[:80], sector[:30], sort)
    sectors = sorted({(c["sector_key"], c["sector"]) for c in store.ranked() if c["sector_key"]}, key=lambda x: x[1])
    return render(request, "index.html", items=items, q=q, sector=sector, sort=sort, sectors=sectors, total=len(store.ranked()))

@app.get("/bedrijf/{slug}", response_class=HTMLResponse)
def bedrijf(request: Request, slug: str):
    c, s = store.company(slug), store.scores().get(slug)
    if not c:
        raise HTTPException(404, "Onbekend bedrijf")
    if not s:
        return render(request, "concept.html", c=c)
    build.S = store.scores()
    body = page_body(build.profile(c, s))
    replies = [r for r in db.meldingen(slug=slug, published=True) if r["kind"] == "weerwoord"]
    peers = [p for p in store.ranked() if p["sector_key"] == c.get("sector_key") and p["slug"] != slug][:4]
    return render(request, "profiel.html", c=c, s=s, body=body, replies=replies, peers=peers)

@app.get("/sector/{key}", response_class=HTMLResponse)
def sector(request: Request, key: str):
    items = [c for c in store.ranked() if c["sector_key"] == key]
    if not items:
        raise HTTPException(404, "Onbekende sector")
    items.sort(key=lambda c: -c["score"]["final10"])
    mean = sum(c["score"]["final10"] for c in items) / len(items)
    return render(request, "sector.html", key=key, items=items, mean=mean)

@app.get("/vergelijk", response_class=HTMLResponse)
def vergelijk(request: Request, s: list[str] = Query(default=[])):
    chosen = []
    for slug in (s or [])[:4]:
        c = next((x for x in store.ranked() if x["slug"] == slug), None)
        if c and c not in chosen:
            chosen.append(c)
    return render(request, "vergelijk.html", chosen=chosen, all=sorted(store.ranked(), key=lambda c: c["company"].lower()))

@app.get("/register", response_class=HTMLResponse)
def register(request: Request):
    return render(request, "register.html", items=areport.load_register())

@app.get("/register/{slug}", response_class=HTMLResponse)
def register_rapport(request: Request, slug: str):
    if not store.SLUG.match(slug):
        raise HTTPException(404)
    p = os.path.join(HERE, "register", "rapporten", slug + ".html")
    if not os.path.exists(p):
        raise HTTPException(404, "Geen rapport")
    return render(request, "rapport.html", body=page_body(open(p, encoding="utf-8").read()), slug=slug)

@app.get("/register/{slug}/badge.svg")
def badge(slug: str):
    p = os.path.join(HERE, "register", "badges", slug + ".svg") if store.SLUG.match(slug) else ""
    if not os.path.exists(p):
        raise HTTPException(404)
    return Response(open(p, encoding="utf-8").read(), media_type="image/svg+xml")

DOCS = {"": ("Methode van de Echte Score", "PLAN.md"), "audit": ("Open Dossier: audit en certificaat", "AUDIT_PLAN.md"),
        "vervolg": ("Beter uitzoeken en wat bedrijven kunnen doen", "PLAN_VERVOLG.md")}

@app.get("/methode", response_class=HTMLResponse)
@app.get("/methode/{doc}", response_class=HTMLResponse)
def methode(request: Request, doc: str = ""):
    if doc not in DOCS:
        raise HTTPException(404)
    title, fn = DOCS[doc]
    txt = open(os.path.join(HERE, fn), encoding="utf-8").read()
    return render(request, "methode.html", title=title, content=markdown.markdown(txt, extensions=["tables", "fenced_code", "sane_lists"]), doc=doc)

# --------------------------------------------------------------------- meldingen en reacties
_rate = defaultdict(list)

@app.get("/bedrijf/{slug}/melding", response_class=HTMLResponse)
def melding_form(request: Request, slug: str, kind: str = "fout"):
    c = store.company(slug)
    if not c:
        raise HTTPException(404)
    return render(request, "melding.html", c=c, kind=kind if kind in db.KINDS else "fout")

@app.post("/bedrijf/{slug}/melding", response_class=HTMLResponse)
def melding_post(request: Request, slug: str, kind: str = Form("fout"), name: str = Form(""), contact: str = Form(""),
                 body: str = Form(""), website: str = Form("")):
    c = store.company(slug)
    if not c:
        raise HTTPException(404)
    ip = request.client.host if request.client else "?"
    now = time.time()
    _rate[ip] = [t for t in _rate[ip] if now - t < 3600]
    if website or kind not in db.KINDS:          # honeypot of onbekend soort
        return render(request, "melding_ok.html", c=c, mid=0)
    if len(_rate[ip]) >= 8:
        raise HTTPException(429, "Te veel meldingen; probeer het later opnieuw.")
    if len(body.strip()) < 15:
        return render(request, "melding.html", c=c, kind=kind, error="Beschrijf de melding wat uitgebreider (minimaal 15 tekens).", name=name, contact=contact, body=body)
    _rate[ip].append(now)
    mid = db.add_melding(slug, kind, name, contact, body)
    return render(request, "melding_ok.html", c=c, mid=mid)

# --------------------------------------------------------------------- API
@app.get("/api/bedrijven")
def api_list(q: str = "", sector: str = ""):
    return [dict(slug=c["slug"], company=c["company"], sector=c["sector_key"], echte_score=c["score"]["final10"], band=c["score"]["band10"],
                 online=c["score"]["naive10"], zekerheid=c["score"]["zekerheid"]) for c in list_items(q, sector)]

@app.get("/api/bedrijven/{slug}")
def api_company(slug: str):
    s = store.scores().get(slug)
    if not s:
        raise HTTPException(404)
    out = {k: s[k] for k in ("slug", "company", "sector_key", "method", "final10", "band10", "naive10", "A", "P", "B", "C", "integrity", "weights",
                             "zekerheid", "coverage", "trend_recent_vs_all", "event_sum", "history", "sector")}
    out["platforms"] = [{k: p[k] for k in ("platform", "rating", "scale", "n", "raw10", "recent10", "shrunk10", "weight", "url")} for p in s["platforms"]]
    out["events"] = [{k: e.get(k) for k in ("date", "type", "severity", "cluster", "consumer_scope", "summary", "source_url", "weight", "contribution")} for e in s["events"]]
    return out

@app.get("/api/register")
def api_register():
    return areport.load_register()

@app.get("/health")
def health():
    return {"ok": True, "bedrijven": len(store.ranked()), "tijd": datetime.now().isoformat(timespec="seconds")}

# --------------------------------------------------------------------- beheer (alleen lokaal)
def admin(request):
    local_only(request)

def flash(request):
    return request.query_params.get("ok"), request.query_params.get("err")

@app.get("/admin", response_class=HTMLResponse)
def admin_home(request: Request):
    admin(request)
    cs = store.all_companies()
    return render(request, "admin/home.html", total=len(cs), drafts=[c for c in cs if c["draft"]], counts=db.counts(), open_n=len(db.meldingen(status="open")),
                  cases=len(_case_slugs()), flash=flash(request))

@app.post("/admin/herbereken")
def admin_recompute(request: Request, statisch: str = Form("")):
    admin(request)
    out = store.run_scoring()
    msg = "Scores herberekend"
    if statisch:
        store.rebuild_static()
        msg += " en statische site opnieuw gebouwd"
    db.log("herbereken", msg)
    return RedirectResponse(f"/admin?ok={msg}", status_code=303)

@app.get("/admin/bedrijven", response_class=HTMLResponse)
def admin_companies(request: Request):
    admin(request)
    cs = store.all_companies()
    for c in cs:
        c["collect"] = store.collect_status(c["slug"])
    return render(request, "admin/bedrijven.html", cs=cs, flash=flash(request))

@app.post("/admin/bedrijven/nieuw")
def admin_new_company(request: Request, name: str = Form(...), slug: str = Form(...), sector_key: str = Form(...), domain: str = Form(""), term: str = Form("")):
    admin(request)
    slug = slug.strip().lower()
    if not store.SLUG.match(slug) or sector_key not in store.SECTORS or store.company(slug):
        return RedirectResponse("/admin/bedrijven?err=Ongeldige of bestaande slug of sector", status_code=303)
    store.save_research(store.stub(slug, name.strip()[:120], sector_key, domain.strip()[:120]))
    store.add_extra(slug, name.strip()[:120], term.strip()[:80])
    db.log("bedrijf nieuw", slug)
    return RedirectResponse(f"/admin/bedrijven?ok={name} toegevoegd als concept. Start het verzamelen en importeer het onderzoek.", status_code=303)

@app.post("/admin/bedrijven/{slug}/verzamel")
def admin_collect(request: Request, slug: str):
    admin(request)
    if not store.company(slug):
        raise HTTPException(404)
    _, started = store.start_collect(slug)
    db.log("verzamel", slug + ("" if started else " (draaide al)"))
    return RedirectResponse(f"/admin/bedrijven?ok={'Verzamelen gestart voor ' + slug if started else 'Draait al voor ' + slug}", status_code=303)

@app.post("/admin/bedrijven/{slug}/import")
async def admin_import(request: Request, slug: str, file: UploadFile = File(...)):
    admin(request)
    raw = await file.read(2_000_000)
    try:
        d = json.loads(raw.decode("utf-8"))
    except Exception:
        return RedirectResponse("/admin/bedrijven?err=Geen geldige JSON", status_code=303)
    errs = store.validate_research(d, slug)
    if errs:
        return RedirectResponse("/admin/bedrijven?err=" + "; ".join(errs)[:300], status_code=303)
    d.pop("draft", None)
    store.save_research(d)
    store.run_scoring()
    db.log("import onderzoek", slug)
    return RedirectResponse(f"/admin/bedrijven?ok=Onderzoek van {slug} geimporteerd en scores herberekend", status_code=303)

@app.get("/admin/meldingen", response_class=HTMLResponse)
def admin_reports(request: Request, status: str = ""):
    admin(request)
    return render(request, "admin/meldingen.html", items=db.meldingen(status=status or None), status=status, names={c["slug"]: c["company"] for c in store.all_companies()}, flash=flash(request))

@app.post("/admin/meldingen/{mid}")
def admin_report_update(request: Request, mid: int, status: str = Form("open"), note: str = Form(""), published: str = Form("")):
    admin(request)
    if status not in db.STATUSES:
        raise HTTPException(400)
    db.update_melding(mid, status, note, bool(published))
    db.log("melding", f"#{mid} {status}{' gepubliceerd' if published else ''}")
    return RedirectResponse("/admin/meldingen?ok=Opgeslagen", status_code=303)

# audits
def _case_slugs():
    d = os.path.join(HERE, "audit", "cases")
    return sorted(x for x in os.listdir(d) if os.path.exists(os.path.join(d, x, "case.json"))) if os.path.isdir(d) else []

def _case(slug):
    if not store.SLUG.match(slug):
        raise HTTPException(404)
    p = os.path.join(HERE, "audit", "cases", slug, "case.json")
    if not os.path.exists(p):
        raise HTTPException(404)
    return json.load(open(p, encoding="utf-8"))

def _save_case(case):
    p = os.path.join(HERE, "audit", "cases", case["slug"], "case.json")
    json.dump(case, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

@app.get("/admin/audits", response_class=HTMLResponse)
def admin_audits(request: Request):
    admin(request)
    rows = []
    for s in _case_slugs():
        c = _case(s)
        r = aengine.evaluate(c)
        rows.append(dict(slug=s, company=c["company"], status=r["status"], unassessed=len(r["unassessed"]), fictief=c.get("fictief"), date=c.get("audit_date")))
    return render(request, "admin/audits.html", rows=rows, flash=flash(request), modules=["webwinkel", "abonnement", "lokale_dienst", "platform"])

@app.post("/admin/audits/nieuw")
def admin_audit_new(request: Request, slug: str = Form(...), company: str = Form(...), module: str = Form("webwinkel")):
    admin(request)
    slug = slug.strip().lower()
    if not store.SLUG.match(slug) or os.path.exists(os.path.join(HERE, "audit", "cases", slug)):
        return RedirectResponse("/admin/audits?err=Ongeldige of bestaande slug", status_code=303)
    os.makedirs(os.path.join(HERE, "audit", "cases", slug, "data"), exist_ok=True)
    _save_case(dict(slug=slug, company=company.strip()[:120], sector_module=module, scope=[], auditor="", second_reviewer="", audit_date=None,
                    criteria={}, improvements=[], company_response=None, auditor_notes=""))
    db.log("audit nieuw", slug)
    return RedirectResponse(f"/admin/audits/{slug}", status_code=303)

@app.post("/admin/audits/demo")
def admin_audit_demo(request: Request):
    admin(request)
    from audit.demo import run
    run()
    db.log("audit demo", "fictieve demo-audits opnieuw gegenereerd")
    return RedirectResponse("/admin/audits?ok=Demo-audits opnieuw gegenereerd", status_code=303)

@app.get("/admin/audits/{slug}", response_class=HTMLResponse)
def admin_audit(request: Request, slug: str):
    admin(request)
    case = _case(slug)
    return render(request, "admin/audit.html", case=case, res=aengine.evaluate(case), crit=applicable(case.get("sector_module", "webwinkel")), levels=LEVELS,
                  has_data=os.path.isdir(os.path.join(HERE, "audit", "cases", slug, "data")) and bool(os.listdir(os.path.join(HERE, "audit", "cases", slug, "data"))),
                  flash=flash(request), lv=areport.lv)

@app.post("/admin/audits/{slug}/opslaan")
async def admin_audit_save(request: Request, slug: str):
    admin(request)
    case = _case(slug)
    f = await request.form()
    for x in applicable(case.get("sector_module", "webwinkel")):
        lvl = f.get("lvl_" + x["id"], "")
        e = case.setdefault("criteria", {}).setdefault(x["id"], {})
        if lvl in LEVELS + ["niet beoordeeld"]:
            if lvl == "niet beoordeeld":
                case["criteria"].pop(x["id"], None)
                continue
            changed = (e.get("level") != lvl) or (e.get("finding") != f.get("fnd_" + x["id"], "").strip())
            e["level"] = lvl
            e["finding"] = f.get("fnd_" + x["id"], "").strip()[:1000]
            e["adverse"] = bool(f.get("adv_" + x["id"])) and x["knockout"]
            if changed:
                e.pop("auto", None)
    for k in ("auditor", "second_reviewer", "audit_date", "company_response", "auditor_notes"):
        if k in f:
            case[k] = f.get(k).strip()[:3000] or None
    case["scope"] = [s.strip() for s in (f.get("scope") or "").split(",") if s.strip()]
    imps = []
    for i in range(1, 6):
        t = (f.get(f"imp_text_{i}") or "").strip()
        if t:
            imps.append(dict(criterion=(f.get(f"imp_crit_{i}") or "").strip(), text=t[:500], deadline=(f.get(f"imp_dl_{i}") or "").strip()))
    case["improvements"] = imps
    _save_case(case)
    db.log("audit opgeslagen", slug)
    return RedirectResponse(f"/admin/audits/{slug}?ok=Opgeslagen", status_code=303)

@app.post("/admin/audits/{slug}/tests")
def admin_audit_tests(request: Request, slug: str):
    admin(request)
    case = _case(slug)
    folder = os.path.join(HERE, "audit", "cases", slug, "data")
    case["tests"] = atests.run_all(folder)
    aengine.apply_suggestions(case)
    _save_case(case)
    db.log("audit tests", slug)
    return RedirectResponse(f"/admin/audits/{slug}?ok=Tests gedraaid ({len(case['tests'])} criteria): bekijk en beoordeel de voorstellen", status_code=303)

@app.post("/admin/audits/{slug}/start")
def admin_audit_start(request: Request, slug: str):
    admin(request)
    case = _case(slug)
    case["started"] = case.get("started") or datetime.now().strftime("%Y-%m-%d")
    _save_case(case)
    items = areport.upsert(areport.load_register(), dict(slug=slug, company=case["company"], status="Audit gestart", started=case["started"], completed=None, valid_until=None,
                                                         scope=", ".join(case.get("scope", [])), report=None, fictief=bool(case.get("fictief"))))
    areport.save_register(items)
    db.log("audit start", slug)
    return RedirectResponse(f"/admin/audits/{slug}?ok=Staat in het register als Audit gestart", status_code=303)

@app.post("/admin/audits/{slug}/publiceer")
def admin_audit_publish(request: Request, slug: str):
    admin(request)
    case = _case(slug)
    if not case.get("audit_date"):
        return RedirectResponse(f"/admin/audits/{slug}?err=Vul eerst de auditdatum in", status_code=303)
    res = aengine.evaluate(case)
    try:
        areport.publish(case, res)
    except ValueError as e:
        return RedirectResponse(f"/admin/audits/{slug}?err={e}", status_code=303)
    db.log("audit gepubliceerd", f"{slug}: {res['status']}")
    return RedirectResponse(f"/admin/audits/{slug}?ok=Gepubliceerd: {res['status']}", status_code=303)

@app.post("/admin/audits/{slug}/intrekken")
def admin_audit_withdraw(request: Request, slug: str, reason: str = Form("")):
    admin(request)
    case = _case(slug)
    if len(reason.strip()) < 5:
        return RedirectResponse(f"/admin/audits/{slug}?err=Geef een reden", status_code=303)
    items = areport.upsert(areport.load_register(), dict(slug=slug, company=case["company"], status="Niet afgerond: " + reason.strip()[:120], started=case.get("started"),
                                                         completed=None, valid_until=None, scope=", ".join(case.get("scope", [])), report=None, fictief=bool(case.get("fictief"))))
    areport.save_register(items)
    db.log("audit niet afgerond", f"{slug}: {reason}")
    return RedirectResponse(f"/admin/audits/{slug}?ok=Gemarkeerd als niet afgerond (blijft in het register)", status_code=303)

@app.get("/admin/log", response_class=HTMLResponse)
def admin_log(request: Request):
    admin(request)
    return render(request, "admin/log.html", rows=db.get_log())

@app.exception_handler(404)
async def not_found(request: Request, exc):
    return render(request, "fout.html", http_status=404, code=404, msg=getattr(exc, "detail", "Pagina niet gevonden")) if request.url.path != "/health" else PlainTextResponse("404", 404)

@app.exception_handler(403)
async def forbidden(request: Request, exc):
    return render(request, "fout.html", http_status=403, code=403, msg=getattr(exc, "detail", "Geen toegang"))
