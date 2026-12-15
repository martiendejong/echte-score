#!/usr/bin/env python3
"""Echte Score v0.2: deterministische scoreberekening uit data/*.json (schema v2) + data/auto/*.json.

Gebruik: python score.py   -> schrijft data/_scores.json, history/*.jsonl en print een overzicht.

Wat is nieuw t.o.v. v0.1:
- Recentheid echt toegepast (recente steekproef Trustpilot en App Store-reviews van de laatste 12 maanden).
- Panelonderzoeken (Consumentenbond, Keuze.nl, enz.) als vierde, zwaar gewogen bron.
- Gebeurtenissen per incident gebundeld (cluster), met schaalfactor voor zakelijk/buitenland.
- Dekking: wat nagekeken is telt mee; 'niets gevonden bij een grondige check' is gunstig, 'niet nagekeken' niet.
- Forensische reviewsignalen uit appdata (bursts, duplicaten, korte 5-sterren).
- Onzekerheidsband uit een formule (bronnen en dekking), niet uit een vaste aanname.
- Sectorbenchmark en meetgeschiedenis.
"""
import json, math, re, glob, os
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
TODAY = date(2026, 12, 15)
METHOD = "v0.2"

# --- Parameters ------------------------------------------------------------
W = {"reviews": 0.30, "panel": 0.25, "evidence": 0.30, "community": 0.15}
PRIOR, PRIOR_STRENGTH = 7.0, 50
EVENT_HALF_LIFE = 2.0         # jaar
PANEL_HALF_LIFE = 3.0         # jaar
NEUTRAL_EVIDENCE = 7.0
CLUSTER_REST = 0.3            # extra gewicht voor overige berichten binnen hetzelfde incident
SCOPE_FACTOR = {"consumer": 1.0, "business": 0.5, "foreign": 0.5, "company": 0.0}
TYPE_FACTOR = {"app": 0.25, "klacht": 0.5, "boeking": 0.6, "default": 1.0}

clamp = lambda x, lo=0.0, hi=10.0: max(lo, min(hi, x))

def num(x):
    if isinstance(x, (int, float)):
        return float(x)
    m = re.search(r"-?\d+(?:[.,]\d+)?", str(x or ""))
    return float(m.group(0).replace(",", ".")) if m else None

def to10(v, scale):
    v, scale = num(v), num(scale)
    return None if v is None or not scale else v / scale * 10

def parse_date(s):
    m = re.match(r"(\d{4})(?:-(\d{2}))?", str(s or ""))
    if not m:
        return None
    mo = int(m.group(2) or 6)
    return date(int(m.group(1)), mo if 1 <= mo <= 12 else 6, 15)

def ptype(name):
    n = name.lower()
    if re.search(r"trip\.com|kayak|hotelscombined|expedia|booking\.com|tripadvisor|agoda", n):
        return "boeking"   # boekingssites: alleen geverifieerde verblijven, structureel hoge cijfers
    if "app" in n or "play store" in n:
        return "app"
    if "klacht" in n:
        return "klacht"
    return "default"

def recent_share(n):
    return 0.0 if not n or n < 15 else 0.4 if n < 50 else 0.6

def compute(d, auto):
    slug = d["slug"]
    # ---- A: reviews --------------------------------------------------------
    plats, appforensic = [], None
    for p in d.get("platforms", []):
        r, sc = p.get("rating"), p.get("scale") or 5
        if r is None or re.search(r"indeed|werkgever|glassdoor", p["platform"], re.I):
            continue
        n = p.get("review_count") or 200
        raw = to10(r, sc)
        rs = p.get("recent_sample") or {}
        app_text = None
        if ptype(p["platform"]) == "app" and rs:
            # Appreviews in de openbare feed hebben altijd tekst en zijn negatiever dan het totaal (dat ook sterren zonder tekst telt):
            # niet vergelijkbaar, dus niet gebruikt voor recentheid, alleen getoond en voor fraudecontrole.
            app_text, rs = rs, {}
        recent10 = to10(rs.get("mean"), sc) if rs.get("mean") is not None else None
        share = recent_share(rs.get("n")) if recent10 is not None else 0.0
        eff = raw if recent10 is None else share * recent10 + (1 - share) * raw
        shrunk = (n * eff + PRIOR_STRENGTH * PRIOR) / (n + PRIOR_STRENGTH)
        w = min(5.0, math.log10(n + 1)) * TYPE_FACTOR[ptype(p["platform"])]
        if p.get("self_reported"):
            w *= 0.3   # cijfer van de eigen website van het bedrijf: geen onafhankelijke bron
        if re.search(r"aggregator|selectra", p["platform"], re.I):
            w *= 0.7
        inv = p.get("invitation_based")
        if isinstance(inv, str):
            inv = True if re.search(r"gemengd|werkt doorgaans met uitnodiging", inv, re.I) else None
        pol = None
        if p.get("pct_5_star") is not None and p.get("pct_1_star") is not None:
            pol = p["pct_5_star"] + p["pct_1_star"]
        plats.append(dict(platform=p["platform"], rating=r, scale=sc, n=p.get("review_count"), raw10=raw,
                          recent10=recent10, recent_n=rs.get("n"), recent_from=rs.get("from"), recent_to=rs.get("to"),
                          eff10=eff, shrunk10=shrunk, weight=w, polarization=pol, invitation=inv,
                          url=p.get("source_url") or p.get("url"), as_of=p.get("as_of"), app_text=app_text))
    A = None
    if plats:
        A = sum(x["shrunk10"] * x["weight"] for x in plats) / sum(x["weight"] for x in plats)
    naive10 = sum(x["raw10"] for x in plats) / len(plats) if plats else None
    rec = [x for x in plats if x["recent10"] is not None]
    n_recent = len(rec)
    trend = round(sum(x["recent10"] - x["raw10"] for x in rec) / len(rec), 2) if rec else None

    # ---- P: panelonderzoeken ----------------------------------------------
    panel = []
    for q in d.get("panel_scores", []):
        text = f'{q.get("metric") or ""} {q.get("source") or ""}'
        if re.search(r"slaging", text, re.I):
            bench, val, n = num(q.get("benchmark")), num(q.get("value")), q.get("n") or 0
            if bench is None or val is None:
                continue
            v = clamp(6.5 + 12 * (val - bench) / 100 * (n / (n + 60)))   # verschil met gemiddelde, gekrompen bij weinig examens
            panel.append(dict(q, value10=round(v, 2), weight=round(min(1.0, math.log10(n + 1) / 3.5), 3), rank_based=False))
            continue
        if re.search(r"prijs|duurder|goedkoop|procent|probleem|niet opgelost|kassabon|op tijd|aandeel", text + " " + str(q.get("scale")), re.I):
            continue  # geen tevredenheidsmaat (prijs, foutpercentage, prestatie): hoort bij gebeurtenissen, niet bij het panel
        v, rank_based = to10(q.get("value"), q.get("scale")), False
        if v is None or (num(q.get("value")) or 0) > (num(q.get("scale")) or 0):
            m = re.search(r"(\d+)\s*(?:e|de|ste)?\s*(?:plek\s*)?van\s*(?:de\s*)?(\d+)", f'{q.get("comparison") or ""} {q.get("metric") or ""}')
            if not m or int(m.group(2)) < 4 or int(m.group(1)) > int(m.group(2)):
                continue
            rk, N = int(m.group(1)), int(m.group(2))
            v, rank_based = 8.0 - 5.0 * (rk - 1) / (N - 1), True   # rangorde binnen peers: 1e = 8, laatste = 3
        age = max(0, TODAY.year - int(q.get("year") or 2025))
        n = q.get("n") or 1000
        w = 0.5 ** (age / PANEL_HALF_LIFE) * min(1.0, math.log10(n + 1) / 3.5) * (0.5 if rank_based else 1.0)
        panel.append(dict(q, value10=round(v, 2), weight=round(w, 3), rank_based=rank_based))
    P = sum(x["value10"] * x["weight"] for x in panel) / sum(x["weight"] for x in panel) if panel else None

    # ---- B: onafhankelijk bewijs -------------------------------------------
    clusters, ev = {}, []
    for i, e in enumerate(d.get("independent_events", [])):
        dt, sev = parse_date(e.get("date")), e.get("severity")
        if sev is None:
            continue
        f = SCOPE_FACTOR.get(e.get("consumer_scope") or "consumer", 1.0)
        if dt is None:
            ev.append(dict(e, weight=0, contribution=0, note="datum onbekend: niet meegeteld", scope_factor=f))
            continue
        w = 0.5 ** (max(0.0, (TODAY - dt).days / 365.25) / EVENT_HALF_LIFE)
        item = dict(e, weight=round(w, 2), contribution=round(sev * w * f, 2), scope_factor=f)
        ev.append(item)
        clusters.setdefault(e.get("cluster") or f"_{i}", []).append(item)
    S = 0.0
    for items in clusters.values():
        cs = sorted((it["contribution"] for it in items), key=lambda x: -abs(x))
        S += cs[0] + CLUSTER_REST * sum(cs[1:])
    cov_list = d.get("coverage", [])
    cov = (sum(1 for c in cov_list if c.get("checked")) / len(cov_list)) if cov_list else 0.5
    if S < 0:
        B = NEUTRAL_EVIDENCE + NEUTRAL_EVIDENCE * math.tanh(S / 9.0)
    else:
        B = NEUTRAL_EVIDENCE + (10 - NEUTRAL_EVIDENCE) * math.tanh(S / 3.0)
        B += 0.7 * cov * (1 - min(1, S))   # schoon dossier bij grondige dekking telt licht positief
    B = clamp(B)

    # ---- C: gemeenschap ------------------------------------------------------
    direction = (d.get("community_sentiment") or {}).get("direction")
    C = None if direction is None else clamp(6.5 + 1.5 * direction)

    # ---- D: integriteit ------------------------------------------------------
    integ, notes = 0.85, []
    pols = [x["polarization"] for x in plats if x["polarization"] is not None]
    if pols:
        pen = clamp((max(pols) - 75) / 25, 0, 1) * 0.30
        if pen > 0:
            integ -= pen
            notes.append(f"Sterk gepolariseerde verdeling (5 sterren + 1 ster = {max(pols)}% van de reviews): geen representatieve steekproef.")
    if any(x["invitation"] is True for x in plats):
        integ -= 0.10
        notes.append("Uitnodigingsgebaseerde reviews: het bedrijf kan zelf beinvloeden wie wordt gevraagd.")
    dflt = [x["raw10"] for x in plats if ptype(x["platform"]) == "default"]
    if len(dflt) >= 2 and max(dflt) - min(dflt) > 4:
        integ -= 0.10
        notes.append("Grote spreiding tussen reviewplatforms (meer dan 4 punten op 10): de platforms meten verschillende groepen of er is sturing.")
    if plats and sum((x["n"] or 0) for x in plats) < 50:
        integ -= 0.10
        notes.append("Zeer weinig reviews in totaal: een score op die basis zegt weinig.")
    if len(plats) <= 1:
        integ -= 0.10
        notes.append("Slechts een reviewplatform beschikbaar: geen kruiscontrole mogelijk.")
    rec_app = ((auto or {}).get("appstore") or {}).get("recent")
    appforensic = None
    if rec_app and rec_app.get("sample_n", 0) >= 100:
        if rec_app["max_reviews_one_day"] / rec_app["sample_n"] > 0.25:
            integ -= 0.10
            notes.append(f"Appreviews: {rec_app['max_reviews_one_day']} van {rec_app['sample_n']} reviews op een dag (burst).")
        if (rec_app.get("unique_text_ratio") or 1) < 0.8:
            integ -= 0.10
            notes.append("Appreviews: veel dubbele reviewteksten.")
        appforensic = {k: rec_app.get(k) for k in ("sample_n", "from", "to", "max_reviews_one_day", "unique_text_ratio", "short_5star_share")}
    for f in d.get("review_integrity_flags", []):
        imp = f.get("integrity_impact") if isinstance(f, dict) else None
        if imp:
            integ += 0.08 * max(-2, min(1, imp))
    integ = clamp(integ, 0.1, 1.0)

    # ---- Eindscore --------------------------------------------------------------
    parts = {"reviews": (A, W["reviews"] * (0.5 + 0.5 * integ) if A is not None else 0),
             "panel": (P, W["panel"]), "evidence": (B, W["evidence"]), "community": (C, W["community"])}
    tot = sum(w for v, w in parts.values() if v is not None)
    final = sum(v * w for v, w in parts.values() if v is not None) / tot
    eff_w = {k: round((w / tot) if v is not None else 0, 3) for k, (v, w) in parts.items()}

    # ---- Onzekerheid (80%-band) ---------------------------------------------
    total_n = sum((x["n"] or 0) for x in plats if ptype(x["platform"]) in ("default", "boeking"))
    sds = {"reviews": (2.2 if total_n < 100 else 1.0 if n_recent else 1.6), "panel": 0.9, "evidence": 0.8 + 1.6 * (1 - cov), "community": 1.5}
    var = sum((eff_w[k] * sds[k]) ** 2 for k in sds if parts[k][0] is not None)
    if P is None:
        var += 0.25 ** 2
    band = round(1.28 * math.sqrt(var), 2)
    zekerheid = "hoog" if band <= 0.65 else "middel" if band <= 1.0 else "laag"

    return dict(slug=slug, company=d["company"], sector_key=d.get("sector_key"), method=METHOD,
                final10=round(final, 2), band10=band, naive10=None if naive10 is None else round(naive10, 2),
                A=None if A is None else round(A, 2), P=None if P is None else round(P, 2), B=round(B, 2),
                C=None if C is None else round(C, 2), integrity=round(integ, 2), integrity_notes=notes,
                weights=eff_w, zekerheid=zekerheid, coverage=round(cov, 2), trend_recent_vs_all=trend,
                n_recent_platforms=n_recent, platforms=plats, panel=panel, events=ev, event_sum=round(S, 2),
                appforensic=appforensic)

def main():
    out = {}
    for f in sorted(glob.glob(os.path.join(HERE, "data", "[a-z]*.json"))):
        d = json.load(open(f, encoding="utf-8"))
        if d.get("draft"):
            continue   # nog niet onderzocht: geen score tonen
        ap = os.path.join(HERE, "data", "auto", d["slug"] + ".json")
        auto = json.load(open(ap, encoding="utf-8")) if os.path.exists(ap) else None
        out[d["slug"]] = compute(d, auto)
    by = {}
    for s in out.values():
        by.setdefault(s["sector_key"], []).append(s)
    for key, L in by.items():
        mean = sum(x["final10"] for x in L) / len(L)
        for x in L:
            x["sector"] = {"key": key, "n": len(L), "mean": round(mean, 2),
                           "rank": 1 + sum(1 for y in L if y["final10"] > x["final10"]),
                           "peers": [y["company"] for y in L if y is not x]}
    os.makedirs(os.path.join(HERE, "history"), exist_ok=True)
    old = {}
    op = os.path.join(HERE, "data_v1", "_scores.json")
    if os.path.exists(op):
        old = json.load(open(op, encoding="utf-8"))
    for slug, s in out.items():
        hp = os.path.join(HERE, "history", slug + ".jsonl")
        lines = [json.loads(l) for l in open(hp, encoding="utf-8") if l.strip()] if os.path.exists(hp) else []
        if not lines and slug in old:
            lines.append({"date": "2026-12-15", "method": "v0.1", "final10": old[slug]["final10"]})
        lines = [l for l in lines if not (l["date"] == TODAY.isoformat() and l["method"] == METHOD)]
        lines.append({"date": TODAY.isoformat(), "method": METHOD, "final10": s["final10"]})
        open(hp, "w", encoding="utf-8").write("\n".join(json.dumps(l) for l in lines) + "\n")
        s["history"] = lines
    json.dump(out, open(os.path.join(HERE, "data", "_scores.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{'bedrijf':14} {'online':>6} {'echt':>5} {'band':>5} {'A':>5} {'P':>5} {'B':>5} {'C':>5} {'integ':>6} {'cov':>4} zek    sector")
    for s in sorted(out.values(), key=lambda x: -x["final10"]):
        print(f"{s['company'][:14]:14} {str(s['naive10']):>6} {s['final10']:>5} {s['band10']:>5} {str(s['A']):>5} {str(s['P']):>5} {s['B']:>5} {str(s['C']):>5} {s['integrity']:>6} {s['coverage']:>4} {s['zekerheid']:6} {s['sector_key']}")

if __name__ == "__main__":
    main()
