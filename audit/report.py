"""Rapporten, badge, register en statusfeed voor Open Dossier."""
import html, json, os
from datetime import date
from .criteria import BY_ID, DOMAINS, applicable
from .engine import evaluate, STATUS_OK, STATUS_IMPROVE, STATUS_FAIL, level_of

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = os.path.join(HERE, "register")
CASES = os.path.join(HERE, "audit", "cases")

E = lambda t: html.escape("" if t is None else str(t))

def fmt_date(s):
    if not s:
        return "n.v.t."
    d = date.fromisoformat(s)
    m = ["januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus", "september", "oktober", "november", "december"]
    return f"{d.day} {m[d.month - 1]} {d.year}"

def css():
    import build
    return build.CSS + """
.fict{background:var(--bad-soft);color:var(--bad);border:1px solid var(--bad);border-radius:12px;padding:12px 16px;font-weight:700;margin:12px 0}
.seal{display:grid;grid-template-columns:auto 1fr;gap:22px;align-items:center}
@media(max-width:600px){.seal{grid-template-columns:1fr}}
.badge{width:150px;height:150px;border-radius:50%;border:8px solid;display:grid;place-content:center;text-align:center;padding:6px}
.badge.ok{border-color:var(--good);background:var(--good-soft);color:var(--good)}.badge.im{border-color:var(--warn);background:var(--warn-soft);color:var(--warn)}.badge.no{border-color:var(--bad);background:var(--bad-soft);color:var(--bad)}
.badge b{font-size:1.02rem;line-height:1.2}.badge span{font-size:.75rem}
.lv{display:inline-block;min-width:92px;text-align:center;padding:2px 8px;border-radius:99px;font-size:.78rem;font-weight:700;white-space:nowrap}
.lv.g{background:var(--good-soft);color:var(--good)}.lv.w{background:var(--warn-soft);color:var(--warn)}.lv.b{background:var(--bad-soft);color:var(--bad)}.lv.n{background:var(--accent-soft);color:var(--accent)}
"""

def lv(level):
    cls = {"aangetoond": "g", "verklaard": "n", "gedeeltelijk": "w", "niet aangetoond": "b",
           "voorbeeldig": "g", "gevorderd": "n", "basis": "w", "onvoldoende": "b", "niet beoordeeld": "b"}.get(level, "n")
    return f'<span class="lv {cls}">{E(level)}</span>'

def status_cls(status):
    return {STATUS_OK: "ok", STATUS_IMPROVE: "im", STATUS_FAIL: "no"}.get(status, "im")

def echte_score(case):
    slug = case.get("echte_score_slug")
    p = os.path.join(HERE, "data", "_scores.json")
    if slug and os.path.exists(p):
        s = json.load(open(p, encoding="utf-8")).get(slug)
        if s:
            return s
    return None

def public_html(case, res):
    status = res["status"]
    crit = applicable(case.get("sector_module", "webwinkel"))
    drows = "".join(f'<tr><td>{E(k)} {E(v["name"])}</td><td>{lv(v["level"])}</td></tr>' for k, v in res["domains"].items())
    crows = ""
    for x in crit:
        e = (case.get("criteria") or {}).get(x["id"]) or {}
        lev = e.get("level") or "niet beoordeeld"
        crows += (f'<tr><td>{x["id"]} {x["kind"]}{" *" if x["knockout"] else ""}</td><td>{E(x["title"])}</td><td>{lv(lev)}</td>'
                  f'<td>{E(e.get("finding") or "Geen bevinding vastgelegd.")}</td></tr>')
    imp = "".join(f'<li><b>{E(i["criterion"])}</b>: {E(i["text"])} Termijn: {E(i["deadline"])}.</li>' for i in case.get("improvements", []))
    imp = imp or "<li>Geen verbeterpunten.</li>"
    resp = case.get("company_response")
    resp_html = (f'<p>"{E(resp)}"</p><p class="small">Reactie ontvangen binnen de termijn van 10 werkdagen; alleen feitelijke correcties zijn verwerkt.</p>'
                 if resp else '<p>Het bedrijf heeft niet (tijdig) gereageerd.</p>')
    tests = case.get("tests") or {}
    trows = "".join(f'<li><b>{E(k)}</b>: {E(t["note"])}</li>' for k, t in tests.items())
    es = echte_score(case)
    es_html = ""
    if es:
        es_html = (f'<h2>Naast de Echte Score</h2><div class="card"><p>De Echte Score (van buiten naar binnen, niet te koop) staat naast dit rapport. '
                   f'Een bedrijf kan transparant zijn en toch een matige dienst leveren; ook dat moet de consument zien.</p>'
                   f'<div class="cmp"><div class="row"><span>Echte Score</span><div class="bar"><i style="width:{es["final10"]*10:.0f}%"></i></div><b>{es["final10"]:.1f}'.replace(".", ",") +
                   f'</b></div></div><p class="small"><a href="../profielen/{E(case["echte_score_slug"])}.html">Volledig profiel</a></p></div>')
    fict = '<div class="fict">FICTIEF VOORBEELD. Bedrijf, gegevens en uitkomsten zijn verzonnen om de werking van het systeem te tonen.</div>' if case.get("fictief") else ""
    badge = f'<div class="badge {status_cls(status)}"><b>{E(status)}</b><span>{E(fmt_date(case.get("audit_date")))}</span></div>'
    validity = (f'geldig tot {fmt_date(res["valid_until"])}' if res["valid_until"] else "geen certificaat")
    recheck = f' Hercontrole uiterlijk {fmt_date(res["recheck_by"])}.' if res.get("recheck_by") else ""
    return f"""<!doctype html><html lang="nl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Open Dossier: {E(case['company'])}</title><meta name="robots" content="noindex"><style>{css()}</style></head><body><div class="wrap">
{fict}
<div class="crumb"><a href="../index.html">Open Dossier</a> / rapport</div>
<h1>{E(case['company'])}</h1>
<p class="sub">Sectormodule {E(case.get('sector_module'))} · audit afgerond {E(fmt_date(case.get('audit_date')))} · {validity} · omvang: {E(', '.join(case.get('scope', [])))}</p>
<div class="card seal" style="margin-top:16px">{badge}
<div><p class="verdict"><b>{E(status)}</b></p><p>{E(res['reason'])}{E(recheck)}</p>
<p class="small">De status zegt iets over openheid en controleerbaarheid, niet over de kwaliteit van de dienstverlening. Dit rapport is gepubliceerd ongeacht de uitkomst (overeenkomst, artikel 4). Auditor: {E(case.get('auditor'))}, tweede beoordelaar: {E(case.get('second_reviewer'))}.</p></div></div>

<h2>Profiel per domein</h2><div class="card"><div class="tw"><table><thead><tr><th>Domein</th><th>Niveau</th></tr></thead><tbody>{drows}</tbody></table></div>
<p class="small">Niveaus: onvoldoende, basis, gevorderd, voorbeeldig. Een niveau is geen cijfer; het geeft aan hoe volwassen en controleerbaar de openheid is.</p></div>

<h2>Criteria en bewijs</h2><div class="card"><div class="tw"><table><thead><tr><th>#</th><th>Criterium</th><th>Bewijs</th><th>Bevinding</th></tr></thead><tbody>{crows}</tbody></table></div>
<p class="small">K = kerncriterium, * = knock-out. <b>Aangetoond</b>: door ons getest. <b>Verklaard</b>: alleen verklaring of documenten. <b>Gedeeltelijk</b>: voldoet in een deel van de gevallen. <b>Niet aangetoond</b>: geen bewijs.</p></div>

{('<h2>Resultaten van de gegevenstests</h2><div class="card"><ul class="plain">' + trows + '</ul><p class="small">Alleen aggregaten; klantgegevens zijn niet bewaard.</p></div>') if trows else ''}

<h2>Verbeterpunten met termijn</h2><div class="card"><ul class="plain">{imp}</ul></div>

<h2>Reactie van het bedrijf</h2><div class="card">{resp_html}</div>

{es_html}

<h2>Hoe dit is vastgesteld</h2><div class="card"><ul class="plain">
<li>Documentenonderzoek, gegevenstests op orders, uitnodigingen, reviews en verwijderlogs, proefbestelling en proefopzegging waar van toepassing, interviews.</li>
<li>Tweede beoordeling door een andere auditor en de toetsingscommissie vóór publicatie.</li>
<li>Gegevens van klanten zijn geminimaliseerd gebruikt, versleuteld bewaard en na afloop verwijderd.</li>
<li>Vaste vergoeding vooraf; geen succesvergoeding; geen advies aan dit bedrijf in de voorafgaande twaalf maanden.</li></ul></div>

<h2>Kanttekeningen</h2><div class="note"><b>Wat het label wel zegt:</b> dat de genoemde criteria zijn getoetst, op de genoemde datum, voor de genoemde omvang. <b>Wat het niet zegt:</b> dat het bedrijf "eerlijk" is, dat de dienst goed is of dat er nooit iets misgaat. Bij een boete, datalek of een burst van reviews volgt een herbeoordeling; bij schending van de voorwaarden wordt het label met reden ingetrokken. Klopt er iets niet aan de feiten? Meld het binnen 14 dagen voor correctie.</div>
<footer>Open Dossier · criteria v0.1 (concept) · rapport gegenereerd uit audit/cases/{E(case['slug'])}/case.json</footer></div></body></html>"""

def confidential_md(case, res):
    out = [f"# Vertrouwelijk auditrapport: {case['company']}", "",
           f"Status: **{res['status']}**. {res['reason']}", f"Auditor: {case.get('auditor')}; tweede beoordelaar: {case.get('second_reviewer')}; datum: {case.get('audit_date')}", ""]
    out += ["## Criteria", ""]
    for x in applicable(case.get("sector_module", "webwinkel")):
        e = (case.get("criteria") or {}).get(x["id"]) or {}
        out.append(f"- **{x['id']} ({x['kind']}{', knock-out' if x['knockout'] else ''})** {x['title']}: {e.get('level') or 'niet beoordeeld'}"
                   f"{' (adverse)' if e.get('adverse') else ''}. {e.get('finding', '')} Bewijs: {', '.join(e.get('evidence', [])) or 'geen'}.")
    out += ["", "## Gegevenstests (volledig)", "", "```json", json.dumps(case.get("tests", {}), indent=1, ensure_ascii=False), "```", "",
            "## Verbeterpunten", ""] + [f"- {i['criterion']}: {i['text']} ({i['deadline']})" for i in case.get("improvements", [])]
    out += ["", "## Notities auditor", "", case.get("auditor_notes", "(leeg)"), ""]
    return "\n".join(out)

def badge_svg(case, res):
    colors = {STATUS_OK: "#256b3a", STATUS_IMPROVE: "#8a5a00", STATUS_FAIL: "#a8321f"}
    col = colors.get(res["status"], "#555")
    st = res["status"]
    w = 80 + 7 * len(st) + 20
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="44" role="img" aria-label="Open Dossier: {E(st)}">'
            f'<rect width="{w}" height="44" rx="8" fill="#1c2321"/><rect x="104" width="{w-104}" height="44" rx="8" fill="{col}"/><rect x="104" width="12" height="44" fill="{col}"/>'
            f'<text x="12" y="19" fill="#fff" font-family="system-ui,Segoe UI,sans-serif" font-size="13" font-weight="700">Open Dossier</text>'
            f'<text x="12" y="35" fill="#cfd6d2" font-family="system-ui,sans-serif" font-size="10">{E(case.get("audit_date"))}</text>'
            f'<text x="116" y="27" fill="#fff" font-family="system-ui,Segoe UI,sans-serif" font-size="12" font-weight="700">{E(st)}</text></svg>')

def qr_svg(url):
    try:
        import qrcode, qrcode.image.svg
        img = qrcode.make(url, image_factory=qrcode.image.svg.SvgPathImage, box_size=10)
        import io
        buf = io.BytesIO()
        img.save(buf)
        return buf.getvalue().decode("utf-8")
    except Exception:
        return None

# ------------------------------------------------------------------ register
def load_register():
    p = os.path.join(REG, "register.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []

def save_register(items):
    os.makedirs(REG, exist_ok=True)
    json.dump(items, open(os.path.join(REG, "register.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    render_register_page(items)

def upsert(items, entry):
    items = [i for i in items if i["slug"] != entry["slug"]]
    items.append(entry)
    return sorted(items, key=lambda x: (x.get("started") or "", x["slug"]), reverse=True)

def render_register_page(items):
    rows = ""
    for i in items:
        st = i["status"]
        cls = "g" if st == STATUS_OK else "w" if st in (STATUS_IMPROVE, "Audit gestart") else "b"
        link = f'<a href="rapporten/{E(i["slug"])}.html">rapport</a>' if i.get("report") else "nog niet gepubliceerd"
        rows += (f'<tr><td>{E(i["company"])}{" (fictief)" if i.get("fictief") and "fictief" not in i["company"] else ""}</td><td><span class="lv {cls}">{E(st)}</span></td><td>{E(fmt_date(i.get("started")))}</td>'
                 f'<td>{E(fmt_date(i.get("completed")))}</td><td>{E(fmt_date(i.get("valid_until")))}</td><td>{E(i.get("scope", ""))}</td><td>{link}</td></tr>')
    page = f"""<!doctype html><html lang="nl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Open Dossier: register</title><meta name="robots" content="noindex"><style>{css()}</style></head><body><div class="wrap">
<h1>Open Dossier: register</h1><p class="sub">Alle gestarte audits, ook de afgebroken of niet geslaagde. Een gestart traject kan niet geruisloos verdwijnen.</p>
<div class="note" style="margin-top:14px"><b>Concept.</b> Criteria v0.1 worden nog extern getoetst; zie AUDIT_PLAN.md. Rapporten met "fictief" zijn voorbeelden.</div>
<h2>Gestarte en afgeronde audits</h2><div class="card"><div class="tw"><table><thead><tr><th>Bedrijf</th><th>Status</th><th>Gestart</th><th>Afgerond</th><th>Geldig tot</th><th>Omvang</th><th>Rapport</th></tr></thead><tbody>{rows or '<tr><td colspan="7">Nog geen audits.</td></tr>'}</tbody></table></div></div>
<footer>Statusfeed per bedrijf: register/status/&lt;slug&gt;.json</footer></div></body></html>"""
    open(os.path.join(REG, "index.html"), "w", encoding="utf-8").write(page)

def publish(case, res):
    """Schrijf publiek rapport, vertrouwelijk rapport, badge, QR, statusfeed en registervermelding."""
    slug = case["slug"]
    if res.get("unassessed"):
        raise ValueError("Niet publiceren: criteria zonder beoordeling: " + ", ".join(res["unassessed"]))
    for sub in ("rapporten", "badges", "status"):
        os.makedirs(os.path.join(REG, sub), exist_ok=True)
    open(os.path.join(REG, "rapporten", slug + ".html"), "w", encoding="utf-8").write(public_html(case, res))
    open(os.path.join(REG, "badges", slug + ".svg"), "w", encoding="utf-8").write(badge_svg(case, res))
    q = qr_svg(f"rapporten/{slug}.html")
    if q:
        open(os.path.join(REG, "badges", slug + "-qr.svg"), "w", encoding="utf-8").write(q)
    cdir = os.path.join(CASES, slug)
    os.makedirs(cdir, exist_ok=True)
    open(os.path.join(cdir, "vertrouwelijk-rapport.md"), "w", encoding="utf-8").write(confidential_md(case, res))
    feed = dict(slug=slug, company=case["company"], status=res["status"], audit_date=case.get("audit_date"), valid_until=res["valid_until"],
                recheck_by=res.get("recheck_by"), scope=case.get("scope"), domains={k: v["level"] for k, v in res["domains"].items()},
                report=f"rapporten/{slug}.html", fictief=bool(case.get("fictief")), criteria_version="0.1", echte_score_slug=case.get("echte_score_slug"))
    json.dump(feed, open(os.path.join(REG, "status", slug + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    items = upsert(load_register(), dict(slug=slug, company=case["company"], status=res["status"], started=case.get("started") or case.get("audit_date"),
                                         completed=case.get("audit_date"), valid_until=res["valid_until"], scope=", ".join(case.get("scope", [])),
                                         report=f"rapporten/{slug}.html", fictief=bool(case.get("fictief"))))
    save_register(items)
    return feed
