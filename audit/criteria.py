"""Open Dossier: criteriacatalogus v0.1 (concept, te toetsen door een externe expert).

K = kern (moet aangetoond zijn voor de hoogste status), A = aanvullend.
knockout = bij een gedocumenteerde overtreding (adverse) altijd de status 'voldoet niet'.
modules = voor welke sectormodules het criterium geldt.
"""

ALL = ["webwinkel", "abonnement", "lokale_dienst", "platform"]

DOMAINS = {
    "A": "Reviewproces",
    "B": "Openheid van gegevens",
    "C": "Klachten en herstel",
    "D": "Consumentenclaims en prijs",
    "E": "Naleving en toezicht",
    "F": "Gegevensbescherming en veiligheid",
    "G": "Bestuur en toetsing",
}

LEVELS = ["aangetoond", "verklaard", "gedeeltelijk", "niet aangetoond"]  # volgorde: sterk naar zwak

def c(id, kind, title, test, knockout=False, modules=None):
    return dict(id=id, domain=id[0], kind=kind, title=title, test=test, knockout=knockout, modules=modules or ALL)

CRITERIA = [
    c("A1", "K", "Uitnodiging bereikt alle klanten of een gedocumenteerde willekeurige steekproef", "Uitnodigingslog naast orderlijst; dekkingspercentage (norm 90%)"),
    c("A2", "K", "Geen selectie op tevredenheid", "Toets: kans op uitnodiging versus retour, klacht, vertraging", knockout=True),
    c("A3", "K", "Geen beloning voor reviews, of gelijk en zichtbaar", "Beleid, uitnodigingsteksten, steekproef"),
    c("A4", "K", "Reviews zijn aan een aankoop gekoppeld en gemarkeerd", "Steekproef van reviews tegen orders (norm 95%)"),
    c("A5", "K", "Openbaar moderatiebeleid; negatieve reviews niet vaker verwijderd dan positieve", "Verwijderlog; vergelijking van verwijderpercentages"),
    c("A6", "K", "Alle reviews gepubliceerd en bewaard volgens vastgelegde termijn", "Platformexport tegen eigen administratie"),
    c("A7", "A", "Onafhankelijke derde verstuurt uitnodigingen en bewaart reviews", "Contract en technische controle"),
    c("A8", "A", "Eigen detectie van nepreviews en melding aan het platform", "Procesbeschrijving en voorbeelden"),
    c("A9", "K", "Geen nepreviews, geen reviews door medewerkers, geen ruil", "Patroonanalyse (bursts, duplicaten, reviewergeschiedenis), interviews, verklaring directie", knockout=True),
    c("B1", "K", "Maandelijks gepubliceerde kernindicatoren (bezorging op tijd, reactietijd, oplossingsratio, storingsminuten)", "Controle van publicatie en brongegevens"),
    c("B2", "A", "Kernindicatoren machineleesbaar beschikbaar (feed)", "Technische controle"),
    c("B3", "K", "Incidenten (datalek, storing) openbaar gemeld met oorzaak, omvang en herstel", "Incidentenlijst, controle tegen nieuws en meldingen"),
    c("B4", "A", "Meetmethode van de indicatoren is gedocumenteerd", "Documentatie"),
    c("C1", "K", "Klachtenprocedure vindbaar, met termijn", "Controle"),
    c("C2", "K", "Responstijd en oplossingspercentage gemeten en gepubliceerd", "Brongegevens en steekproef"),
    c("C3", "K", "Aansluiting bij een geschillencommissie waar van toepassing", "Bewijs van aansluiting"),
    c("C4", "A", "Proefvraag en proefklacht beantwoord binnen de toegezegde termijn", "Onaangekondigde tests"),
    c("D1", "K", "Totaalprijs vooraf, geen verborgen kosten", "Proefbestelling", modules=["webwinkel", "abonnement", "platform", "lokale_dienst"]),
    c("D2", "K", "Kortingsclaims juist (referentieprijs volgens de Omnibus-regels)", "Prijshistorie, steekproef", modules=["webwinkel", "abonnement", "platform"]),
    c("D3", "K", "Opzeggen is even makkelijk als afsluiten", "Proefopzegging", modules=["abonnement", "platform"]),
    c("D4", "A", "Duurzaamheidsclaims onderbouwd", "Documenten"),
    c("E1", "K", "Openheid over lopende zaken en besluiten van ACM, AP of rechter, met opvolging", "Register; controle tegen openbare bronnen"),
    c("E2", "K", "Geen onopgevolgd besluit van een toezichthouder of rechter", "Controle tegen openbare bronnen", knockout=True),
    c("E3", "A", "Intern nalevingsprogramma", "Documenten"),
    c("F1", "K", "Heldere privacyverklaring en datalekprocedure; meldingen aan de AP tijdig", "Documenten en incidentenlijst"),
    c("F2", "A", "Onafhankelijke beveiligingstoets (ISO 27001, pentest)", "Bewijs"),
    c("G1", "K", "Eindverantwoordelijke benoemd voor reviews, klachten en cijfers", "Organisatieoverzicht"),
    c("G2", "A", "Jaarlijkse interne of externe toetsing van het reviewproces", "Rapport"),
    c("G3", "K", "Directieverklaring dat aangeleverde gegevens volledig zijn", "Ondertekende verklaring"),
    c("G4", "A", "Gegevens beschikbaar voor onafhankelijk onderzoek", "Overeenkomst"),
]

BY_ID = {x["id"]: x for x in CRITERIA}

def applicable(module):
    return [x for x in CRITERIA if module in x["modules"]]
