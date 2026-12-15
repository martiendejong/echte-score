#!/usr/bin/env python3
"""Genereert profielen/*.html en profielen/index.html uit data/*.json en data/_scores.json."""
import json, glob, os, re, html
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(HERE, "data", "_scores.json"), encoding="utf-8"))
V1 = json.load(open(os.path.join(HERE, "data_v1", "_scores.json"), encoding="utf-8")) if os.path.exists(os.path.join(HERE, "data_v1", "_scores.json")) else {}
OUT = os.path.join(HERE, "profielen")
MAANDEN = ["jan", "feb", "mrt", "apr", "mei", "jun", "jul", "aug", "sep", "okt", "nov", "dec"]

def clean(t):
    """Geen gedachtestreepjes (huisregel); HTML-escaped."""
    t = "" if t is None else str(t)
    t = t.replace(" — ", " · ").replace("—", " · ").replace(" – ", " · ").replace("–", "-")
    return html.escape(t)

def fmt(x, n=1):
    return "n.v.t." if x is None else f"{x:.{n}f}".replace(".", ",")

def dutch_date(s):
    m = re.match(r"(\d{4})(?:-(\d{2}))?", str(s or ""))
    if not m:
        return "datum onbekend"
    if m.group(2) and 1 <= int(m.group(2)) <= 12:
        return f"{MAANDEN[int(m.group(2)) - 1]} {m.group(1)}"
    return m.group(1) if "-" not in str(s) else str(s)

def link(url, label=None):
    if not url:
        return ""
    host = urlparse(url).netloc.replace("www.", "")
    return f'<a href="{html.escape(url)}" target="_blank" rel="noopener noreferrer">{clean(label or host)}</a>'

CSS = """
:root{--bg:#f6f5f1;--card:#fff;--ink:#1c2321;--muted:#5d6762;--line:#e3e1d8;--accent:#1f6f5c;--accent-soft:#e1efe9;
--bad:#a8321f;--bad-soft:#f8e4df;--warn:#8a5a00;--warn-soft:#f9edcf;--good:#256b3a;--good-soft:#e0f0e4;--track:#e9e7df}
@media (prefers-color-scheme:dark){:root{--bg:#141816;--card:#1c2220;--ink:#eceae3;--muted:#a3aca7;--line:#2f3835;--accent:#5fc3a6;--accent-soft:#1c3a32;
--bad:#f08a76;--bad-soft:#3b211c;--warn:#e8bf63;--warn-soft:#3a2f12;--good:#7fd098;--good-soft:#1b3323;--track:#2a3330}}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.wrap{max-width:960px;margin:0 auto;padding:24px 16px 64px}
a{color:var(--accent)}a:focus-visible,summary:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
h1{font-size:clamp(1.7rem,4vw,2.4rem);line-height:1.15;margin:.2em 0 .1em}
h2{font-size:1.25rem;margin:2.2em 0 .6em;padding-top:.4em}
.crumb{font-size:.9rem;color:var(--muted)}.sub{color:var(--muted);margin:.2em 0 0}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:20px}
.hero{display:grid;grid-template-columns:auto 1fr;gap:28px;align-items:center;margin-top:20px}
@media(max-width:640px){.hero{grid-template-columns:1fr;justify-items:start}}
.ring{position:relative;width:170px;height:170px}.ring svg{width:100%;height:100%;transform:rotate(-90deg)}
.ring .num{position:absolute;inset:0;display:grid;place-content:center;text-align:center}
.ring .num b{font-size:2.6rem;line-height:1}.ring .num span{font-size:.85rem;color:var(--muted)}
.cmp{display:grid;gap:10px;margin:.6em 0}
.cmp .row{display:grid;grid-template-columns:150px 1fr 56px;gap:10px;align-items:center;font-size:.95rem}
@media(max-width:480px){.cmp .row{grid-template-columns:100px 1fr 48px}}
.bar{height:12px;border-radius:99px;background:var(--track);overflow:hidden}.bar i{display:block;height:100%;border-radius:99px;background:var(--accent)}
.bar.alt i{background:var(--muted)}
.chip{display:inline-block;padding:2px 10px;border-radius:99px;font-size:.8rem;font-weight:600;background:var(--accent-soft);color:var(--accent);white-space:nowrap}
.chip.bad{background:var(--bad-soft);color:var(--bad)}.chip.warn{background:var(--warn-soft);color:var(--warn)}.chip.good{background:var(--good-soft);color:var(--good)}
.verdict{font-size:1.05rem;margin:.6em 0 0}
table{width:100%;border-collapse:collapse;font-size:.92rem}
th,td{text-align:left;padding:9px 8px;border-bottom:1px solid var(--line);vertical-align:top}
th{font-size:.78rem;text-transform:uppercase;letter-spacing:.04em;color:var(--muted)}
.tw{overflow-x:auto}td.n,th.n{text-align:right;white-space:nowrap}
.tl{list-style:none;padding:0;margin:0}.tl li{display:grid;grid-template-columns:86px 1fr;gap:14px;padding:12px 0;border-bottom:1px solid var(--line)}
@media(max-width:520px){.tl li{grid-template-columns:1fr}}
.tl .d{font-weight:600;color:var(--muted);font-size:.9rem}.tl p{margin:.2em 0}.small{font-size:.85rem;color:var(--muted)}
ul.plain{padding-left:1.1em;margin:.3em 0}ul.plain li{margin:.3em 0}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:16px}@media(max-width:700px){.grid2{grid-template-columns:1fr}}
.note{background:var(--warn-soft);border:1px solid var(--line);border-radius:12px;padding:14px 16px;font-size:.92rem}
details{margin:.6em 0}summary{cursor:pointer;font-weight:600}
footer{margin-top:48px;color:var(--muted);font-size:.85rem}
.idx{display:grid;grid-template-columns:36px minmax(0,1.4fr) minmax(0,2fr) 96px;gap:14px;align-items:center;padding:14px 0;border-bottom:1px solid var(--line);text-decoration:none;color:inherit}
@media(max-width:640px){.idx{grid-template-columns:28px 1fr 70px}.idx .bars{grid-column:2/4;order:5}}
.idx:hover{background:var(--accent-soft)}.idx .rk{color:var(--muted);font-weight:700}.idx .big{font-size:1.5rem;font-weight:700;text-align:right}
"""

def recent_cell(p):
    if p.get("recent10") is None:
        return "n.b."
    d = p["recent10"] - p["raw10"]
    arrow = "▲" if d > 0.4 else "▼" if d < -0.4 else "="
    return f'{fmt(p["recent10"])} {arrow}<br><span class="small">n={p["recent_n"]}</span>'

def ring(score10):
    r, c = 74, 2 * 3.14159 * 74
    off = c * (1 - max(0, min(10, score10)) / 10)
    col = "var(--bad)" if score10 < 4 else "var(--warn)" if score10 < 6 else "var(--good)"
    return (f'<svg viewBox="0 0 170 170" role="img" aria-label="Echte Score {fmt(score10)} van 10"><circle cx="85" cy="85" r="{r}" fill="none" stroke="var(--track)" stroke-width="14"/>'
            f'<circle cx="85" cy="85" r="{r}" fill="none" stroke="{col}" stroke-width="14" stroke-linecap="round" stroke-dasharray="{c:.1f}" stroke-dashoffset="{off:.1f}"/></svg>')

def bar(v, cls=""):
    w = 0 if v is None else max(0, min(10, v)) * 10
    return f'<div class="bar {cls}" aria-hidden="true"><i style="width:{w:.0f}%"></i></div>'

def sev_chip(sev):
    if sev is None:
        return ""
    if sev <= -2:
        return f'<span class="chip bad">ernstig negatief ({sev:g})</span>'
    if sev < 0:
        return f'<span class="chip warn">negatief ({sev:g})</span>'
    if sev == 0:
        return '<span class="chip">neutraal (0)</span>'
    return f'<span class="chip good">positief (+{sev:g})</span>'

def v1_delta(slug, s):
    o = V1.get(slug)
    if not o:
        return ""
    dlt = s["final10"] - o["final10"]
    return f'<br>v0.1: {fmt(o["final10"])}'

def open_dossier_line(slug):
    """Toon de Open Dossier-status naast de Echte Score als er een audit is (apart signaal, geen invloed op de score)."""
    import glob as _g
    for f in _g.glob(os.path.join(HERE, "register", "status", "*.json")):
        fd = json.load(open(f, encoding="utf-8"))
        if fd.get("echte_score_slug") == slug:
            fict = " (fictief)" if fd.get("fictief") else ""
            return (f'<p class="small"><b>Open Dossier{fict}:</b> {clean(fd["status"])}, audit {clean(fd.get("audit_date"))}, '
                    f'<a href="../register/{clean(fd["report"])}">rapport</a>. Dit is een apart signaal over openheid en wijzigt de Echte Score niet.</p>')
    return ""

def sector_line(s):
    sc = s.get("sector") or {}
    if sc.get("n", 0) < 2:
        return ""
    return f'Sector {clean(str(sc["key"]).replace("_", " "))}: plaats {sc["rank"]} van {sc["n"]} (gemiddelde {fmt(sc["mean"])}, vergeleken met {clean(", ".join(sc["peers"][:4]))}). '

def trend_line(s):
    t = s.get("trend_recent_vs_all")
    if t is None:
        return "Recente reviews konden niet apart worden bepaald. "
    return f'Recente reviews liggen {fmt(abs(t))} punt {"hoger" if t > 0.2 else "lager" if t < -0.2 else "gelijk"} {"dan" if abs(t) > 0.2 else "aan"} het totaalgemiddelde. '

def hist_line(s):
    h = s.get("history") or []
    if len(h) >= 2:
        return f'Eerdere meting (methode {h[0]["method"]}): {fmt(h[0]["final10"])}.'
    return "Eerste meting."

def verdict(s):
    if s["naive10"] is None:
        return "Er zijn te weinig reviewscores om te vergelijken met het onderliggende bewijs."
    delta = s["final10"] - s["naive10"]
    if delta <= -1.0:
        return "Het online sterrenbeeld is gunstiger dan het onafhankelijke bewijs rechtvaardigt."
    if delta >= 0.7:
        return "Het online sterrenbeeld is somberder dan het onafhankelijke bewijs rechtvaardigt."
    return "Het online sterrenbeeld en het onafhankelijke bewijs liggen dicht bij elkaar."

def profile(d, s):
    q = d.get("data_quality") or {}
    plats = {p["platform"]: p for p in s["platforms"]}
    zk_cls = {"hoog": "good", "middel": "warn", "laag": "bad"}[s["zekerheid"]]
    w = s["weights"]
    rows = ""
    for p in s["platforms"]:
        cnt = "onbekend" if p["n"] is None else format(p["n"], ",").replace(",", ".")
        rows += (f'<tr><td>{clean(p["platform"])}</td><td class="n">{fmt(p["rating"])} / {p["scale"]}</td>'
                 f'<td class="n">{cnt}</td>'
                 f'<td class="n">{"n.v.t." if p["polarization"] is None else str(p["polarization"]) + "%"}</td>'
                 f'<td class="n">{fmt(p["raw10"])}</td><td class="n">{recent_cell(p)}</td><td class="n">{fmt(p["shrunk10"])}</td><td class="n">{fmt(p["weight"], 2)}</td>'
                 f'<td>{link(p["url"], "bron")}</td></tr>')
    if not rows:
        rows = '<tr><td colspan="9">Geen reviewplatforms met een bruikbare score gevonden.</td></tr>'
    raw_plats = {p["platform"]: p for p in d.get("platforms", [])}
    # extra platform-info (reacties, uitnodigingen)
    extra = []
    for p in d.get("platforms", []):
        bits = []
        if p.get("reviews_last_12_months") and p.get("review_count"):
            bits.append(f'{p["reviews_last_12_months"]:,} van {p["review_count"]:,} reviews uit de laatste 12 maanden'.replace(",", "."))
        if p.get("reply_note"):
            bits.append(p["reply_note"])
        if p.get("invitation_note"):
            bits.append(p["invitation_note"])
        if p.get("note") and p.get("rating") is not None:
            bits.append(p["note"])
        if bits:
            extra.append(f'<li><b>{clean(p["platform"])}:</b> {clean(" ".join(bits))}</li>')
    ev = ""
    for e in sorted(s["events"], key=lambda e: str(e.get("date") or ""), reverse=True):
        adj = f'<p class="small">Weging aangepast: {clean(e["adjust_reason"])}</p>' if e.get("adjust_reason") else ""
        ev += (f'<li><div class="d">{dutch_date(e.get("date"))}</div><div>{sev_chip(e.get("severity_used", e.get("severity")))} '
               f'<span class="small">{clean(str(e.get("type", "")).replace("_", " "))}</span>'
               f'<p>{clean(e.get("summary"))}</p><p class="small">Weging door recentheid: {fmt(e.get("weight"), 2)} · {link(e.get("source_url"), "bron")}</p>{adj}</div></li>')
    if not ev:
        ev = "<li><div></div><div>Geen gebeurtenissen gevonden.</div></li>"
    notes = "".join(f"<li>{clean(n)}</li>" for n in s["integrity_notes"])
    flags = ""
    for f in d.get("review_integrity_flags", []):
        if isinstance(f, str):
            flags += f"<li>{clean(f)}</li>"
        else:
            t = f.get("summary") or f.get("detail") or f.get("flag") or ""
            flags += f'<li>{clean(t)} {link(f.get("source_url"), "bron") if f.get("source_url") else ""}</li>'
    cs = d.get("community_sentiment") or {}
    themes = "".join(f"<li>{clean(t)}</li>" for t in cs.get("themes", []))
    csrc = " · ".join(link(u) for u in cs.get("sources", []) if u)
    compl = ""
    for c in d.get("complaint_signals", []):
        if c.get("figure"):
            compl += f'<li><b>{clean(c.get("source"))}:</b> {clean(c.get("figure"))} ({clean(c.get("period") or "periode onbekend")}) {link(c.get("source_url"), "bron")}</li>'
        elif c.get("note"):
            compl += f'<li><b>{clean(c.get("source"))}:</b> {clean(c.get("note"))}</li>'
    gaps = "".join(f"<li>{clean(g)}</li>" for g in q.get("gaps", []))
    dirlab = {-2: "duidelijk negatief", -1: "licht negatief", 0: "neutraal", 1: "licht positief", 2: "duidelijk positief"}.get(cs.get("direction"), "onbekend")
    ntot = s["band10"]
    if s["panel"]:
        pr = "".join(f'<tr><td>{clean(q.get("source"))}</td><td>{clean(q.get("metric"))}</td><td class="n">{clean(q.get("value"))} / {clean(q.get("scale"))}</td><td class="n">{clean(q.get("year"))}</td><td>{clean(q.get("comparison") or "")}</td><td>{link(q.get("source_url"), "bron")}</td></tr>' for q in s["panel"])
        panel_html = f'<div class="tw"><table><thead><tr><th>Bron</th><th>Maat</th><th class="n">Score</th><th class="n">Jaar</th><th>Vergelijking</th><th>Bron</th></tr></thead><tbody>{pr}</tbody></table></div><p class="small">Onafhankelijke panelonderzoeken met steekproef zijn het moeilijkst te manipuleren en wegen daarom zwaar. Eigen klanttevredenheidscijfers van het bedrijf tellen niet mee.</p>'
    else:
        panel_html = "<p>Geen onafhankelijk panelonderzoek gevonden. Daardoor is de zekerheid lager en weegt de rest zwaarder.</p>"
    cov_rows = "".join(f'<li><b>{clean(c.get("source"))}</b>: {"nagekeken" if c.get("checked") else "niet nagekeken"}, {clean(c.get("findings") if c.get("findings") is not None else "?")} bevindingen. {clean(c.get("note") or "")}</li>' for c in d.get("coverage", []))
    cov_html = f'<p>Dekking: <b>{round(s["coverage"]*100)}%</b> van de bronnen die we hadden willen nalopen is ook echt nagelopen. Zonder dekking is "niets gevonden" geen goed nieuws; bij hoge dekking telt een schoon dossier licht positief.</p><ul class="plain">{cov_rows}</ul>'
    forensic = "".join(f'<li>{clean(p["platform"])}: de {p["app_text"].get("n")} nieuwste reviews met tekst ({p["app_text"].get("from")} tot {p["app_text"].get("to")}) geven gemiddeld {fmt(p["app_text"].get("mean"))} van 5. Dit zijn alleen reviews met tekst en daarom negatiever dan het totaalgemiddelde (dat ook sterren zonder tekst telt): niet vergelijkbaar en niet gebruikt voor de score.</li>' for p in s["platforms"] if p.get("app_text"))
    if s.get("appforensic"):
        a = s["appforensic"]
        forensic += f'<li>Forensische check op {a["sample_n"]} recente appreviews ({a["from"]} tot {a["to"]}): maximaal {a["max_reviews_one_day"]} reviews op een dag, {round((a["unique_text_ratio"] or 0)*100)}% unieke teksten, {a["short_5star_share"]}% van de 5-sterren zonder echte tekst. Geen afwijkingen is geen bewijs van echtheid.</li>' if not any("burst" in n or "dubbele" in n for n in s["integrity_notes"]) else ""
    A, B, C = s["A"], s["B"], s["C"]
    return f"""<!doctype html><html lang="nl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{clean(d['company'])}: Echte Score {fmt(s['final10'])}</title><meta name="robots" content="noindex"><style>{CSS}</style></head><body><div class="wrap">
<div class="crumb"><a href="index.html">Echte Score</a> / voorbeeldprofiel</div>
<h1>{clean(d['company'])}</h1>
<p class="sub">{clean(d.get('sector'))} · {clean(d.get('country'))} · {link('https://' + d['domain'], d['domain']) if d.get('domain') else ''} · peildatum {clean(d.get('collected_on'))}</p>
<p class="sub">{clean(d.get('one_line_context'))}</p>

<div class="card hero"><div class="ring">{ring(s['final10'])}<div class="num"><b>{fmt(s['final10'])}</b><span>van 10</span></div></div>
<div><div><span class="chip {zk_cls}">zekerheid: {s['zekerheid']}</span> <span class="small">Reële band ongeveer {fmt(max(0, s['final10']-ntot))} tot {fmt(min(10, s['final10']+ntot))}</span></div>
<div class="cmp" style="margin-top:14px"><div class="row"><span>Echte Score</span>{bar(s['final10'])}<b>{fmt(s['final10'])}</b></div>
<div class="row"><span>Online sterren</span>{bar(s['naive10'], 'alt')}<b>{fmt(s['naive10'])}</b></div></div>
<p class="verdict"><b>{verdict(s)}</b></p>
<p class="small">{sector_line(s)}{trend_line(s)}{hist_line(s)}</p>{open_dossier_line(d["slug"])}
<p class="small">"Online sterren" is het ongewogen gemiddelde van de gevonden platformscores, omgerekend naar 10 (4,2 van 5 sterren = 8,4). De Echte Score weegt reviews op aantal, betrouwbaarheid en recentheid en combineert ze met onafhankelijk bewijs.</p></div></div>

<h2>Opbouw van de score</h2><div class="card"><div class="cmp">
<div class="row"><span>Reviews, gecorrigeerd ({round(w['reviews']*100)}%)</span>{bar(A)}<b>{fmt(A)}</b></div>
<div class="row"><span>Panelonderzoeken ({round(w['panel']*100)}%)</span>{bar(s['P'])}<b>{fmt(s['P'])}</b></div>
<div class="row"><span>Onafhankelijk bewijs ({round(w['evidence']*100)}%)</span>{bar(B)}<b>{fmt(B)}</b></div>
<div class="row"><span>Gemeenschap ({round(w['community']*100)}%)</span>{bar(C)}<b>{fmt(C)}</b></div>
<div class="row"><span>Betrouwbaarheid reviews</span>{bar(s['integrity']*10)}<b>{round(s['integrity']*100)}%</b></div></div>
<p class="small">Hoe lager de betrouwbaarheid van de online reviews, hoe minder zwaar ze meetellen en hoe meer het bewijs uit toezicht, rechtspraak, consumentenorganisaties en gemeenschap gaat tellen. De gewichten hierboven zijn de daadwerkelijk gebruikte gewichten voor dit bedrijf.</p></div>

<h2>Reviewplatforms</h2><div class="card"><div class="tw"><table><thead><tr><th>Platform</th><th class="n">Score</th><th class="n">Aantal</th><th class="n">5 + 1 ster</th><th class="n">Op 10</th><th class="n">Recent</th><th class="n">Gecorrigeerd</th><th class="n">Gewicht</th><th>Bron</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="small">Gecorrigeerd = recentheid (indien bekend) en krimp naar een gemiddelde bij weinig reviews. Het gewicht volgt het aantal reviews (logaritmisch); app stores en klachtenplatforms tellen minder mee omdat ze andere groepen of in-app verzoeken meten.</p>
{"<ul class='plain'>" + "".join(extra) + "</ul>" if extra else ""}</div>

<h2>Panelonderzoeken</h2><div class="card">{panel_html}</div>
<h2>Onafhankelijk bewijs</h2><div class="card"><ul class="tl">{ev}</ul>
<p class="small">Gebeurtenissen tellen mee met een halfwaardetijd van 2 jaar. Eigen opgaven van het bedrijf zijn waar mogelijk niet als bewijs gebruikt. Totaal gewogen ernst: {fmt(s['event_sum'], 1)}.</p></div>

<h2>Wat is nagekeken</h2><div class="card">{cov_html}</div>
<h2>Betrouwbaarheid van de reviews</h2><div class="card"><ul class="plain">{notes}{flags}{forensic}</ul></div>

<h2>Gemeenschap en klachten</h2><div class="card"><p>Richting: <b>{dirlab}</b></p><ul class="plain">{themes}</ul>{"<p class='small'>Bronnen: " + csrc + "</p>" if csrc else ""}
{"<h3 style='font-size:1rem'>Klachtencijfers</h3><ul class='plain'>" + compl + "</ul>" if compl else ""}</div>

<h2>Wat we niet konden vaststellen</h2><div class="card"><p>Zekerheid van de dataverzameling: <b>{clean(q.get('confidence'))}</b>.</p><ul class="plain">{gaps}</ul></div>

<h2>Kanttekeningen</h2><div class="note"><b>Dit is een voorbeeldprofiel uit een experiment, geen oordeel.</b> De data zijn op {clean(d.get('collected_on'))} verzameld uit openbare bronnen, waar mogelijk rechtstreeks, anders via zoekresultaten en samenvattingen (zie "Wat we niet konden vaststellen"). De scores zijn een indicatie op basis van methode v0.2 en niet gecontroleerd door het bedrijf. Een bedrijf dat meer onderzocht wordt of meer in het nieuws komt, kan meer gebeurtenissen laten zien: dekking is nog niet gelijk gemaakt. Niets hier beweert dat een bedrijf reviews heeft gemanipuleerd; waar een signaal staat, gaat het om een gedocumenteerd feit met bron. Fouten of aanvullingen kunnen worden gemeld voor correctie.</div>

<details><summary>Hoe is dit berekend?</summary><div class="card"><p>Echte Score = gewogen gemiddelde van reviews (30% maal betrouwbaarheidsfactor), panelonderzoeken (25%), onafhankelijk bewijs (30%) en gemeenschap (15%); ontbrekende onderdelen vallen weg. De platformscores worden lineair naar 10 omgerekend, per platform gekromd naar een gemiddelde van 7,0 bij weinig reviews (krimp met gewicht 50) en gewogen op log10 van het aantal reviews (maximaal 5). Reviews: recentheid (60% recente steekproef als n groot genoeg), krimp en logaritmisch aantal. Gebeurtenissen: ernst volgens vaste rubric van -3 tot +2, halfwaardetijd 2 jaar, per incident gebundeld (worst case plus 30% van de rest), zakelijk of buitenland halve weging, verzadigend rond neutraal 7,0; schoon dossier telt licht positief naar mate van dekking. De band is een 80%-interval uit de onzekerheid per onderdeel. Betrouwbaarheid start op 85% en gaat omlaag bij sterke polarisatie (5 + 1 ster boven 75%), uitnodigingsgebaseerde reviews, grote spreiding tussen platforms, slechts een platform en gedocumenteerde transparantieproblemen. Volledige methode en code: PLAN.md en score.py.</p></div></details>
<footer>Echte Score · voorbeeldprofiel · methode v0.2 · gegenereerd uit data/{d['slug']}.json</footer></div></body></html>"""

def index(items):
    rows = ""
    for i, (d, s) in enumerate(items, 1):
        rows += (f'<a class="idx" href="{d["slug"]}.html"><span class="rk">{i}</span><span><b>{clean(d["company"])}</b><br><span class="small">{clean(d.get("sector"))} · zekerheid {s["zekerheid"]}</span></span>'
                 f'<span class="bars cmp"><span class="row" style="grid-template-columns:90px 1fr 40px"><span class="small">Echt</span>{bar(s["final10"])}<b>{fmt(s["final10"])}</b></span>'
                 f'<span class="row" style="grid-template-columns:90px 1fr 40px"><span class="small">Online</span>{bar(s["naive10"], "alt")}<b>{fmt(s["naive10"])}</b></span></span>'
                 f'<span class="big">{fmt(s["final10"])}<br><span class="small">± {fmt(s["band10"])}{v1_delta(d["slug"], s)}</span></span></a>')
    return f"""<!doctype html><html lang="nl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Echte Score: voorbeeldprofielen</title><meta name="robots" content="noindex"><style>{CSS}</style></head><body><div class="wrap">
<h1>Echte Score</h1><p class="sub">Een eerlijker oordeel dan het gemiddelde aantal sterren. {len(items)} voorbeeldprofielen (methode v0.2), peildatum 15 december 2026.</p>
<div class="note" style="margin-top:16px"><b>Experiment.</b> Scores zijn indicaties op basis van openbare bronnen en methode v0.2, geen oordeel over bedrijven. Lees per profiel de kanttekeningen en wat niet vastgesteld kon worden.</div>
<h2>Hoe het werkt, kort</h2><div class="card"><ul class="plain">
<li><b>Reviews worden gecorrigeerd</b> voor aantal, recentheid (waar bekend), polarisatie en uitnodigingsbeleid. Open platforms trekken vaker ontevreden klanten aan, uitnodigingsplatforms juist tevreden klanten; beide vertekenen.</li>
<li><b>Onafhankelijk bewijs telt mee</b>: toezichthouders, rechters, consumentenorganisaties, datalekken, storingen, met bron en datum.</li>
<li><b>Hoe minder betrouwbaar de reviews, hoe minder ze meetellen.</b></li>
<li><b>Elk getal is herleidbaar</b> naar een bron, en bij weinig data tonen we een lagere zekerheid.</li></ul></div>
<h2>De profielen</h2><div class="card" style="padding:6px 20px">{rows}</div>
<h2>Wat opvalt</h2><div class="card"><ul class="plain" id="obs">__OBS__</ul></div>
<footer>Methode: PLAN.md · berekening: score.py · data: data/*.json</footer></div></body></html>"""

def main():
    os.makedirs(OUT, exist_ok=True)
    items = []
    for f in sorted(glob.glob(os.path.join(HERE, "data", "[a-z]*.json"))):
        d = json.load(open(f, encoding="utf-8"))
        if d["slug"] in S:
            items.append((d, S[d["slug"]]))
    items.sort(key=lambda x: -x[1]["final10"])
    for d, s in items:
        open(os.path.join(OUT, d["slug"] + ".html"), "w", encoding="utf-8").write(profile(d, s))
    obs = json.load(open(os.path.join(HERE, "observaties.json"), encoding="utf-8")) if os.path.exists(os.path.join(HERE, "observaties.json")) else []
    page = index(items).replace("__OBS__", "".join(f"<li>{clean(o)}</li>" for o in obs))
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(page)
    print("geschreven:", len(items) + 1, "bestanden in", OUT)

if __name__ == "__main__":
    main()
