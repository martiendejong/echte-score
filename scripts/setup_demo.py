"""Maakt een werkende demo met uitsluitend FICTIEVE bedrijven, zodat de repo direct draait.

python scripts/setup_demo.py [--force]

Schrijft data/*.json (fictieve onderzoeksdata), berekent de scores, draait de demo-audits en bouwt de statische pagina's.
Weigert te draaien als data/ al echte bedrijfsdata bevat (tenzij --force), zodat je eigen onderzoek niet wordt overschreven.
"""
import json, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
DATA = os.path.join(HERE, "data")

def plat(name, rating, scale, n, inv=None, p5=None, p1=None, recent=None, self_reported=False, note="FICTIEF"):
    d = dict(platform=name, rating=rating, scale=scale, review_count=n, as_of="2026-12-15", pct_5_star=p5, pct_1_star=p1, invitation_based=inv,
             source_url="https://example.com/fictief", note=note)
    if recent:
        d["recent_sample"] = dict(n=recent[0], mean=recent[1], **{"from": "2026-11-20", "to": "2026-12-14"})
    if self_reported:
        d["self_reported"] = True
    return d

def ev(date, typ, sev, cluster, summary, scope="consumer"):
    return dict(date=date, type=typ, severity=sev, cluster=cluster, consumer_scope=scope, summary=summary, source_url="https://example.com/fictief", magnitude="fictief")

def cov(checked=True):
    return [dict(source=s, checked=checked, findings=0, note="Fictief: niets gevonden") for s in
            ("Toezichthouder", "Autoriteit Persoonsgegevens", "Geschillencommissie", "Consumentenorganisatie", "Rechtspraak en nieuws", "Forums")]

def co(slug, name, sector_key, platforms, panel, events, direction, context, coverage=True, conf="medium", flags=None):
    return dict(company=name, slug=slug, domain="example.com", sector=sector_key, sector_key=sector_key, country="NL", collected_on="2026-12-15",
                one_line_context="FICTIEF BEDRIJF voor demonstratie. " + context, platforms=platforms, panel_scores=panel, independent_events=events,
                coverage=cov(coverage), complaint_signals=[], community_sentiment=dict(direction=direction, themes=["Fictief thema"], sources=["https://example.com/fictief"]),
                review_integrity_flags=flags or [], data_quality=dict(confidence=conf, gaps=["Fictieve gegevens: geen echte bronnen"]))

def panel(src, metric, value, scale, year, n, cmp=""):
    return dict(source=src, metric=metric, value=value, scale=scale, year=year, n=n, comparison=cmp, source_url="https://example.com/fictief")

DEMO = [
    co("voorbeeld-webwinkel", "Voorbeeld Webwinkel B.V. (fictief)", "retail_online",
       [plat("Trustpilot", 3.9, 5, 5200, True, 62, 8, (20, 3.6)), plat("Kiyoh", 9.0, 10, 4100, True), plat("Apple App Store", 4.7, 5, 20000)],
       [panel("Fictief consumentenpanel", "Klanttevredenheid webwinkels", 7.4, 10, 2026, 3000)],
       [ev("2026-05", "servicestoring", -1, "storing-2026", "Fictieve storing van een dag in de bestelmodule."),
        ev("2026-02", "onderscheiding", 1, "award-2026", "Fictieve onderscheiding op basis van een klantpanel.")], 0,
       "Webwinkel in huishoudelijke artikelen.", flags=[dict(flag="uitnodiging", summary="Nodigt klanten uit voor reviews.", source_url="https://example.com/fictief", integrity_impact=0)]),
    co("fictief-energie", "Fictief Energie N.V.", "energie",
       [plat("Trustpilot", 2.9, 5, 9800, False, 34, 41, (20, 2.7)), plat("Apple App Store", 4.2, 5, 40000)],
       [panel("Fictief consumentenpanel", "Klanttevredenheid energieleveranciers", 6.1, 10, 2026, 2500)],
       [ev("2026-09", "datalek", -2, "lek-2026", "Fictief datalek bij een dochter met tienduizenden klanten."),
        ev("2026-11", "toezichthouder", -1, "lek-2026", "Fictief onderzoek van een toezichthouder naar hetzelfde datalek."),
        ev("2025-03", "consumentenorganisatie", -1, "tarief-2025", "Fictieve kritiek van een consumentenorganisatie op een tariefwijziging.")], -1,
       "Energieleverancier voor consumenten."),
    co("demo-telecom", "Demo Telecom B.V. (fictief)", "telecom",
       [plat("Trustpilot", 1.8, 5, 12000, False, 8, 80, (20, 1.6)), plat("Apple App Store", 4.3, 5, 90000)],
       [panel("Fictief consumentenpanel", "Klanttevredenheid internetproviders", 7.2, 10, 2026, 10000)],
       [ev("2026-07", "storing", -2, "storing-2026", "Fictieve landelijke storing van enkele uren."),
        ev("2026-03", "toezichthouder", -1, "belletjes-2026", "Fictief onderzoek naar verkoopbelletjes, afgesloten met een toezegging.")], -1,
       "Aanbieder van internet en tv.", flags=[dict(flag="verborgen", summary="Reviewteksten niet zichtbaar voor klanten.", source_url="https://example.com/fictief", integrity_impact=-1)]),
    co("proef-rijschool", "Proef Rijschool (fictief)", "rijschool",
       [plat("Google Maps", 4.9, 5, 31, None, None, None, None, True, "FICTIEF; cijfer van de eigen website")],
       [dict(source="CBR (fictief)", metric="Slagingspercentage eerste praktijkexamen B", value=41, scale=100, year=2026, n=38, benchmark=52,
             comparison="Gemiddelde regio 52% (fictief)", source_url="https://example.com/fictief")],
       [], 1, "Kleine lokale rijschool.", coverage=True, conf="low"),
    co("testbank-fictief", "Testbank (fictief)", "bank",
       [plat("Trustpilot", 3.4, 5, 5400, False, 30, 30, (20, 3.2)), plat("Apple App Store", 4.6, 5, 200000)],
       [panel("Fictief consumentenpanel", "Klanttevredenheid banken", 7.0, 10, 2026, 6000)],
       [ev("2026-01", "storing", -1, "storing-banking-2026", "Fictieve storing in het mobiel bankieren van een middag.")], 0,
       "Retailbank voor consumenten."),
]

def main(force=False):
    os.makedirs(DATA, exist_ok=True)
    real = [f for f in os.listdir(DATA) if f.endswith(".json") and not f.startswith("_") and f[:-5] not in {d["slug"] for d in DEMO}]
    if real and not force:
        print("data/ bevat al andere bedrijven (" + ", ".join(real[:4]) + "...). Gebruik --force om toch de demo toe te voegen; er wordt niets verwijderd.")
        return 1
    for d in DEMO:
        json.dump(d, open(os.path.join(DATA, d["slug"] + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    import score
    score.main()
    from audit.demo import run
    from audit.cli import load, save
    from audit.engine import evaluate
    from audit.report import publish
    run()
    case = load("voorbeeld-webwinkel")
    case["echte_score_slug"] = "voorbeeld-webwinkel"       # toont de Open Dossier-status op het profiel
    save(case)
    publish(case, evaluate(case))
    import build
    build.main()
    print("Demo klaar: start de applicatie met  python -m uvicorn app.main:app --host 127.0.0.1 --port 8793")
    return 0

if __name__ == "__main__":
    sys.exit(main("--force" in sys.argv))
