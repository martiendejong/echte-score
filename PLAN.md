# Echte Score: plan voor een eerlijker reviewoordeel

Werknaam: **Echte Score**. Doel: per bedrijf een score die dichter bij de werkelijke dienstverlening ligt dan het gemiddelde aantal sterren op Google of Trustpilot.

## 1. Probleem

| Vertekening | Hoe het gebeurt | Wat we ermee doen |
|---|---|---|
| Oude reviews wegen mee | Een bedrijf dat 8 jaar geleden goed was, houdt 4,6 sterren terwijl de service nu slecht is | Recentheidsweging (halfwaardetijd 12 maanden) en trendaanduiding |
| Selectieve uitnodigingen | Alleen tevreden klanten krijgen een uitnodiging (gated reviews, Kiyoh/Klantenvertellen-flows) | Open platforms (Trustpilot, Google, app stores) zwaarder dan uitnodigingsplatforms |
| Review farming | Gekochte, geruilde of beloonde 5-sterrenreviews, bursts in korte tijd | Integriteitssignalen: J-curve (veel 5 en 1, weinig 2-4), bursts, platformmeldingen, nieuws |
| Weinig reviews | 4,9 sterren op 12 reviews zegt niets | Bayesiaanse krimp naar een neutraal gemiddelde bij kleine aantallen |
| Reviews missen feiten | Een boete van de toezichthouder of datalek staat niet in de sterren | Onafhankelijke bewijsstroom: toezichthouders, rechters, consumentenorganisaties, datalekken, uitval |
| Eén platform | Sterren verschillen per platform en doelgroep | Meerdere platforms, gewogen op aantal (log) en onderlinge afwijking |

## 2. Bestaande oplossingen (reuse-check)

- **ReviewMeta / Fakespot** (Amazon, productreviews): gecorrigeerd gemiddelde door verdachte reviews minder te laten wegen. Gesloten bron, Fakespot is gestopt. Idee overgenomen, code niet te gebruiken.
- **Null Fake** (open source, MIT, alleen Amazon): per review 0-100 nepkans, daaruit gecorrigeerd gemiddelde. Alleen productreviews, niet voor dienstverleners. Inspiratie.
- **Academische datasets/modellen** (Yelp, GPT-2 fake reviews, Google Maps AI-reviewset): bruikbaar voor een latere tekst-classifier, geen kant-en-klaar Google-reviewsysteem.
- Conclusie: niets dat bedrijven als geheel scoort op meerdere bronnen plus onafhankelijk bewijs. **Zelf bouwen**, met ideeën van ReviewMeta/Null Fake voor de reviewcorrectie.

## 3. Databronnen (alleen openbaar)

1. Reviewplatforms: Google Maps, Trustpilot, Kiyoh/Klantenvertellen, app stores. Fase 1: handmatig/semi-handmatig verzamelen met bronlink en datum. Fase 2: officiële API's of toegestane datafeeds (let op gebruiksvoorwaarden; Google staat scrapen niet toe, gebruik Places API).
2. Toezicht en geschillen: ACM, Autoriteit Persoonsgegevens, Geschillencommissies, Kifid, rechtspraak.nl, ILT.
3. Consumentenorganisaties en media: Consumentenbond, Radar, Kassa, Tweakers, nieuws.
4. Community: Reddit, Tweakers Gathering, forums (richting en thema's, geen losse anekdotes).
5. Operationeel: uitval, bezorgcijfers, statuspagina's, datalekken.
6. Later: KvK/insolventie, werknemersreviews (Glassdoor) als signaal over interne gezondheid.

## 4. Scoremodel (v0.1)

Schaal 0-10, ook omgerekend naar 5 sterren zodat het vergelijkbaar is met wat mensen kennen.

- **A. Gecorrigeerde reviewscore (45%)**: per platform de recente beoordeling (laatste 12 maanden) 60% + totaalscore 40%; Bayesiaanse krimp bij kleine n; platformgewicht = log(n); J-curve-correctie.
- **B. Onafhankelijk bewijs (30%)**: som van gebeurtenissen met ernst (-3 .. +2), gewogen met halfwaardetijd van 2 jaar.
- **C. Gemeenschap en klachten (15%)**: richting op Reddit/Tweakers/forums en officiële klachtcijfers.
- **D. Reviewintegriteit (modifier, 0-100%)**: bepaalt hoeveel A meetelt. Lage integriteit = A telt minder, B en C meer. Wordt apart getoond als "Betrouwbaarheid van de online reviews".
- **Zekerheid (laag/middel/hoog)**: hoeveel bronnen, hoe recent, hoeveel gaten. Getoond naast elke score; bij lage zekerheid een bereik in plaats van één getal.

Elke score is herleidbaar: elk datapunt heeft bronlink en datum, elke afwijking van het gemiddelde heeft een uitleg.

## 5. Profielpagina (wat de bezoeker ziet)

1. Echte Score naast "Online sterren" met het verschil en een uitleg in één zin.
2. Zekerheid en peildatum.
3. Opbouw: de vier componenten met bronnen.
4. Tijdlijn van gebeurtenissen.
5. Reviewintegriteit: wat we wel en niet konden vaststellen.
6. Methodologie en recht van weerwoord.

## 6. Risico's en spelregels

- **Juridisch**: alleen feiten met bron, neutrale formulering, geen beschuldigingen die niet in een bron staan. Recht van weerwoord en correctieprocedure. Label "indicatie, geen oordeel".
- **Manipulatie van onze eigen score**: alleen openbare, controleerbare bronnen; geen betaalde profielen die de score beïnvloeden; transparante methodologie.
- **Platformvoorwaarden**: Google Places API of toegestane feeds, geen ongeoorloofd scrapen.
- **Privacy**: geen persoonsgegevens van individuele reviewers.
- **Eerlijkheid over onzekerheid**: bij weinig data tonen we dat, niet een schijnnauwkeurig getal.

## 7. Fasering

1. **Nu**: tien voorbeeldprofielen op handmatig verzamelde openbare data (deze map).
2. **Fase 2**: dataverzameling automatiseren (Places API, toegestane feeds, nieuws- en toezichthoudersmonitor), score berekenen met script, periodiek herberekenen.
3. **Fase 3**: tekstanalyse van reviews (burst-detectie, stijlvergelijking, reviewergeschiedenis) met open modellen.
4. **Fase 4**: publieke site met zoeken, weerwoordproces, bedrijfsaccounts (zonder score-invloed) en API.

## 8. Bestanden in deze map

- `data/*.json`: verzamelde, gebrondate data per bedrijf
- `score.py`: scoreberekening (deterministisch, herhaalbaar)
- `build.py`: genereert de HTML-profielen
- `profielen/*.html`: de tien voorbeeldprofielen en `index.html`

---

# Fase 2 en methode v0.2 (15 december 2026)

## Wat fase 2 heeft opgeleverd

`collect.py` haalt automatisch data op uit open, toegestane bronnen en schrijft ze naar `data/auto/<bedrijf>.json`:

| Adapter | Bron | Status | Wat het oplevert |
|---|---|---|---|
| appstore | iTunes Search/Lookup API en Apple's openbare reviewfeed | werkt | App-score, aantal, 500 nieuwste tekstreviews, burst- en duplicaatdetectie |
| news | Google News RSS (8 zoekopdrachten per bedrijf) | werkt | Kandidaat-gebeurtenissen met categorie en maandtelling, nieuws-trend laatste 12 versus 12 maanden daarvoor |
| courts | rechtspraak.nl open data | uitgeschakeld | De `q`-parameter filtert niet betrouwbaar (altijd het totaal), eerst uitzoeken |
| Trustpilot | Business API | licentie nodig | Nu: een pagina per bedrijf gelezen zoals een bezoeker (nieuwste 20 reviews). Structureel: API of partnerfeed aanvragen, scrapen staat in hun voorwaarden niet toe |
| Google Places | Places API | sleutel nodig | Beoordeling, aantal en nieuwste 5 reviews per locatie |
| Kiyoh | partnerfeed | aanvragen | Uitnodigingsplatform, apart wegen |

Onderzoeksagents doen het werk dat nog niet te automatiseren is (lezen van bronnen, controle van koppen) volgens `RESEARCH_BRIEF.md`, met een vast schema en een rubric voor de ernst.

## Verbeteringen in methode v0.2

1. **Recentheid echt toegepast**: de nieuwste Trustpilot-reviews (60% van het gewicht bij voldoende reviews) in plaats van een totaalgemiddelde van jaren.
2. **Panelonderzoeken** (Consumentenbond, Keuze.nl, Test-Aankoop, YouGov) als vierde bron. Moeilijkst te manipuleren: een steekproef, geen zelfselectie. Prijs- en foutenpercentages tellen niet mee als tevredenheid.
3. **Incidenten gebundeld**: een datalek met onderzoek, claim en nieuws telt als een incident (zwaarste plus 30% van de rest), zodat veel nieuws niet dubbel telt.
4. **Vaste ernstrubric** (bedragen en aantallen getroffenen) in plaats van gevoel, plus schaalfactor voor zakelijke klanten en buitenland.
5. **Dekking**: elke bron die wel of niet is nagelopen wordt vastgelegd. "Niets gevonden bij 80% dekking" telt licht positief, "niet nagekeken" niet. Dit vermindert het nadeel van bedrijven die vaak in het nieuws zijn.
6. **Forensische reviewchecks**: bursts op een dag, dubbele teksten, 5-sterren zonder tekst.
7. **Onzekerheidsband uit een formule**: elk onderdeel heeft een eigen onzekerheid (recentheid bekend of niet, dekking), samen een 80%-interval.
8. **Sectorbenchmark**: plaats binnen de sector, want telecom en energie scoren structureel lager dan supermarkten.
9. **Meetgeschiedenis** (`history/`): elke run wordt bewaard zodat een trend zichtbaar wordt.

## Wat we onderweg leerden

- **App-reviews met tekst zijn niet vergelijkbaar met het totaalgemiddelde.** Apple's openbare feed bevat alleen reviews met tekst; die zijn bij elke app veel negatiever (rond 1,5 tot 3,5) dan het totaalgemiddelde (4,3 tot 4,8), omdat sterren zonder tekst en in-app-verzoeken positief uitvallen. Eerste versie las dit als "app is ineens slechter"; nu alleen gebruikt voor fraudecontrole en weergegeven met uitleg.
- Agents leveren soms tegenstrijdige cijfers (score en sterverdeling). Regel: tegenstrijdig is `null` met uitleg.
- Koppen zijn leads, geen bewijs. De collector stelt alleen voor; een agent leest de bron.

## Volgende stappen (fase 3)

1. Trustpilot Business API of partnerfeed en Google Places API-sleutel regelen, zodat recentheid niet van een pagina-steekproef afhangt.
2. Reviewteksten analyseren (stijlovereenkomst, reviewergeschiedenis, taalpatronen) met een open model; labelset uit academische data.
3. Rechtspraak.nl-koppeling repareren (ECLI-feed met inhoudelijke zoekopdracht) en ACM/AP-persberichten als RSS.
4. Kalibreren tegen onafhankelijke panelscores: kijk hoe goed de Echte Score voorspelt wat Consumentenbond en Keuze.nl vinden, en stel de gewichten daarop af.
5. Wekelijkse run met `history/` en een trendgrafiek per bedrijf; alert bij grote bewegingen.
6. Weerwoordprocedure en juridische toets vóór publicatie.
