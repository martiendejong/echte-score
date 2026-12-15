"""Synthetische testdata en demo-audits (alles fictief), om de tooling end-to-end te kunnen tonen en testen."""
import csv, json, os, random
from datetime import date, timedelta
from . import tests as T
from .engine import apply_suggestions, evaluate
from .report import publish, CASES, load_register, save_register, upsert

WORDS_A = "snel netjes goed prima traag duidelijk onduidelijk vriendelijk stroef compleet beschadigd tevreden teleurgesteld verpakking levering klantenservice prijs kwaliteit retour pakket".split()
WORDS_B = "bestelling product dienst website app factuur betaling bezorger medewerker winkel artikel garantie".split()

def text(rng, n=12):
    return " ".join(rng.choice(WORDS_A + WORDS_B) for _ in range(n)) + f" ref{rng.randint(1000, 99999)}"

def write(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)

def generate(folder, scenario, seed=7, n_orders=12000):
    rng = random.Random(seed)
    os.makedirs(folder, exist_ok=True)
    start = date(2026, 1, 1)
    orders, invites, reviews, removals = [], [], [], []
    gated = scenario == "scheef"
    for i in range(n_orders):
        dt = start + timedelta(days=rng.randint(0, 333))
        ret, comp, late = rng.random() < 0.08, rng.random() < 0.04, rng.random() < 0.10
        issue = ret or comp or late
        oid = f"o{i:05d}"
        orders.append([oid, dt.isoformat(), round(rng.uniform(10, 400), 2), int(ret), int(comp), int(late)])
        p_inv = (0.95 if not issue else 0.40) if gated else 0.915
        if rng.random() < p_inv:
            invites.append([oid, (dt + timedelta(days=7)).isoformat()])
            if rng.random() < 0.18:
                # rating hangt af van ervaring
                base = [1, 2, 2, 3, 3] if issue else [3, 4, 4, 5, 5, 5, 5]
                rating = rng.choice(base)
                linked = oid if (gated or rng.random() < 0.875) else ""
                reviews.append([f"r{len(reviews):05d}", (dt + timedelta(days=rng.randint(8, 20))).isoformat(), rating, text(rng), f"u{rng.randint(1, 10**6)}", linked])
    if gated:
        day = date(2026, 6, 12)
        for k in range(60):
            reviews.append([f"r{len(reviews):05d}", day.isoformat(), 5, "Top winkel snelle levering en zeer goede service altijd weer tevreden over deze webwinkel " + ("a" * (k % 3)), f"b{k % 12}", ""])
    # verwijderingen
    removed_ids = set()
    for r in reviews:
        rating = int(r[2])
        p = (0.08 if rating <= 2 else 0.03 if rating >= 4 else 0.02) if not gated else (0.15 if rating <= 2 else 0.01)
        if rng.random() < p:
            removals.append([r[0], r[1], r[2], rng.choice(["geen klant", "smaad", "spam", "persoonsgegevens"])])
            removed_ids.add(r[0])
    platform = [[r[0]] for r in reviews if r[0] not in removed_ids]
    write(os.path.join(folder, "orders.csv"), ["order_id", "date", "value", "returned", "complaint", "delivered_late"], orders)
    write(os.path.join(folder, "invites.csv"), ["order_id", "invite_date"], invites)
    write(os.path.join(folder, "reviews.csv"), ["review_id", "date", "rating", "text", "reviewer_id", "order_id"], reviews)
    write(os.path.join(folder, "removals.csv"), ["review_id", "date", "rating", "reason"], removals)
    write(os.path.join(folder, "platform_export.csv"), ["review_id"], platform)

def manual(levels):
    return {cid: dict(level=lv, finding=fi, evidence=["documenten", "interview"]) for cid, (lv, fi) in levels.items()}

def build_case(slug, company, scenario, audit_date="2026-12-15"):
    folder = os.path.join(CASES, slug, "data")
    generate(folder, scenario)
    case = dict(slug=slug, company=company, fictief=True, sector_module="webwinkel", audit_date=audit_date, started="2026-10-05",
                scope=["reviewproces", "klachten", "openheid van gegevens", "prijs en claims"], auditor="Auditor A (fictief)",
                second_reviewer="Auditor B (fictief)", echte_score_slug=None, criteria={}, improvements=[])
    case["tests"] = T.run_all(folder)
    if scenario == "voorbeeld":
        case["criteria"] = manual({
            "A3": ("aangetoond", "Uitnodigingsteksten en beleid gecontroleerd; geen beloning aangetroffen."),
            "B1": ("gedeeltelijk", "Bezorging op tijd en reactietijd worden gepubliceerd; oplossingspercentage klachten niet."),
            "B3": ("aangetoond", "Twee incidenten in het afgelopen jaar zijn openbaar gemeld met oorzaak en herstel."),
            "C1": ("aangetoond", "Procedure vindbaar met termijn van 14 dagen."),
            "C2": ("gedeeltelijk", "Responstijd gepubliceerd; oplossingspercentage wordt intern gemeten maar niet gepubliceerd."),
            "C3": ("aangetoond", "Aansluiting bij de geschillencommissie aangetoond."),
            "D1": ("aangetoond", "Proefbestelling: geen verborgen kosten."),
            "D2": ("aangetoond", "Prijshistorie van 30 artikelen gecontroleerd; referentieprijzen kloppen."),
            "E1": ("aangetoond", "Lopende zaken staan op de website, vergeleken met openbare bronnen."),
            "E2": ("verklaard", "Directieverklaring; geen openbaar besluit gevonden. Niet onafhankelijk getest."),
            "F1": ("aangetoond", "Privacyverklaring en datalekprocedure beoordeeld; twee meldingen tijdig gedaan."),
            "G1": ("aangetoond", "Eindverantwoordelijke is benoemd."),
            "G3": ("aangetoond", "Ondertekende directieverklaring ontvangen."),
            "A7": ("niet aangetoond", "Uitnodigingen worden door het bedrijf zelf verstuurd."),
            "A8": ("verklaard", "Procesbeschrijving ontvangen, geen voorbeelden getoond."),
            "B2": ("niet aangetoond", "Geen machineleesbare feed."), "B4": ("aangetoond", "Meetmethode gedocumenteerd."),
            "C4": ("aangetoond", "Proefvraag beantwoord binnen 24 uur."), "D4": ("aangetoond", "Niet van toepassing op het assortiment; geen claims gevonden."),
            "E3": ("verklaard", "Nalevingsprogramma beschreven."), "F2": ("aangetoond", "Penetratietest van 2026 ingezien."),
            "G2": ("niet aangetoond", "Geen jaarlijkse toetsing."), "G4": ("niet aangetoond", "Geen afspraak over onderzoekstoegang."),
        })
        case["improvements"] = [
            dict(criterion="A4", text="Koppel alle reviews aan een order; hercontrole met een steekproef van 200.", deadline="3 maanden"),
            dict(criterion="A5", text="Leg uit waarom negatieve reviews vaker worden verwijderd, of herzie het moderatiebeleid.", deadline="3 maanden"),
            dict(criterion="B1 en C2", text="Publiceer het oplossingspercentage van klachten maandelijks.", deadline="6 maanden")]
        case["company_response"] = ("Wij herkennen de bevindingen over A4 en A5 en nemen de verbeterpunten over. Het verwijderpercentage voor negatieve reviews "
                                    "komt vooral door reviews zonder aankoop; dat hebben we nu toegelicht in het moderatiebeleid. (fictieve reactie)")
    else:
        na = "Niet aangeleverd binnen de termijn."
        case["criteria"] = manual({"A3": ("verklaard", "Alleen beleid ontvangen."), "B1": ("niet aangetoond", na), "B3": ("niet aangetoond", "Geen incidentenlijst aangeleverd."),
                                   "C1": ("aangetoond", "Procedure vindbaar."), "C2": ("niet aangetoond", na), "C3": ("niet aangetoond", na),
                                   "D1": ("aangetoond", "Proefbestelling: geen verborgen kosten."), "D2": ("niet aangetoond", na), "E1": ("niet aangetoond", na),
                                   "E2": ("verklaard", "Directieverklaring; niet onafhankelijk getest."), "F1": ("verklaard", "Alleen documenten ontvangen."),
                                   "G1": ("aangetoond", "Eindverantwoordelijke is benoemd."), "G3": ("niet aangetoond", "Directieverklaring is niet ondertekend."),
                                   "A7": ("niet aangetoond", na), "A8": ("niet aangetoond", na), "B2": ("niet aangetoond", na), "B4": ("niet aangetoond", na),
                                   "C4": ("niet aangetoond", na), "D4": ("niet aangetoond", na), "E3": ("niet aangetoond", na), "F2": ("niet aangetoond", na),
                                   "G2": ("niet aangetoond", na), "G4": ("niet aangetoond", na)})
        case["improvements"] = [dict(criterion="A2", text="Stop selectie bij het uitnodigen: nodig alle klanten uit.", deadline="1 maand"),
                                dict(criterion="A9", text="Verwijder de piek van gelijkluidende reviews en onderzoek de herkomst.", deadline="1 maand")]
        case["company_response"] = "Wij betwisten de uitleg van de gegevens en hebben een eigen analyse aangeleverd. (fictieve reactie)"
    apply_suggestions(case)
    return case

def run():
    results = {}
    for slug, name, scen in (("voorbeeld-webwinkel", "Voorbeeld Webwinkel B.V. (fictief)", "voorbeeld"),
                             ("scheve-webshop", "Scheve Webshop B.V. (fictief)", "scheef")):
        case = build_case(slug, name, scen)
        res = evaluate(case)
        os.makedirs(os.path.join(CASES, slug), exist_ok=True)
        json.dump(case, open(os.path.join(CASES, slug, "case.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        publish(case, res)
        results[slug] = res
    # een gestart maar niet afgerond traject blijft zichtbaar in het register
    items = upsert(load_register(), dict(slug="zwijgende-winkel", company="Zwijgende Winkel B.V.", status="Audit gestart", started="2026-11-02",
                                         completed=None, valid_until=None, scope="reviewproces, klachten", report=None, fictief=True))
    save_register(items)
    return results
