# Echte Score: plan voor beter uitzoeken, en wat bedrijven zelf kunnen doen

Peildatum 15 december 2026. Dit plan bouwt voort op `PLAN.md` (methode v0.2) en de 25 voorbeeldprofielen.

## 0. Bestaande oplossingen (reuse-check)

| Wat | Dekt | Advies |
|---|---|---|
| **Trustpilot, Kiyoh, Google, Trusted Shops, Yotpo, Reviews.io** (reviewplatforms en -software) | Verzamelen en tonen van reviews, deels met verificatie en Omnibus-moderatie | Als bron en als partner gebruiken, niet nabouwen. Ze zijn zelf belanghebbend (bedrijven betalen) en tonen geen onafhankelijk oordeel |
| **ISO 20488** (norm voor online consumentenreviews), **ACM-richtlijnen** en de **Omnibus-regels** (nepreviews verboden sinds 28 mei 2022; verkopers moeten controleren of een review van een echte consument komt; boetes tot 900.000 euro per overtreding, [ACM](https://www.acm.nl/nl/publicaties/acm-aanpak-verkoop-nepreviews-nieuwe-stap-bestrijding-online-misleiding)) | Spelregels voor reviewverzameling | Gebruiken als basis voor ons programma voor bedrijven. De tekst van ISO 20488 zelf nog controleren (niet gevonden in de zoekresultaten) |
| **Digital Fairness Act** (voorstel van de Commissie, 11 november 2026, nog niet van kracht; naar verwachting 2027 of later) | Gaat nepreviews en manipulatieve ontwerpen EU-breed regelen | Volgen: het maakt eerlijke reviewverzameling straks verplicht en ons programma relevanter |
| **Panelonderzoeken** (Consumentenbond, Keuze.nl, Test-Aankoop, YouGov, CBR, ACSI/Klantenmonitor, KiM) | Echte steekproeven | Hoofdbron voor ijking, geen concurrent. Samenwerking of licentie onderzoeken |
| **Open academische fake-review-modellen** en datasets (Yelp, GPT-2-sets, Google Maps AI-reviewset) | Tekstclassificatie | Als startpunt voor reviewforensiek. Geen kant-en-klaar Google-systeem |
| **Fakespot / ReviewMeta / Null Fake** | Gecorrigeerde Amazon-scores | Alleen inspiratie; Null Fake (MIT) is productgericht |

Conclusie: niets combineert een onafhankelijke score met een programma waarmee bedrijven zelf eerlijker kunnen worden. **Zelf bouwen**, met bovenstaande als bouwstenen en bronnen.

---

## Deel A: Plan om het beter uit te zoeken

### A1. Wat de tweede ronde ons leerde (de zwaktes van nu)
1. Veel gegevens komen via zoekresultaten, samenvattingen of tweedehandssites; Google Maps ontbreekt vrijwel overal.
2. Recentheid hangt aan een steekproef van 20 Trustpilot-reviews. Dat is ruis.
3. Appreviews met tekst zijn niet vergelijkbaar met totaalcijfers (negatiever door selectie).
4. Panelonderzoek ontbreekt bij 13 van de eerste 20 bedrijven.
5. Gebeurtenissen komen vooral uit koppen; de ernst hangt nog van het oordeel van een agent af.
6. Bedrijven die vaker in het nieuws komen, krijgen meer gebeurtenissen en dus een lagere score; kleine bedrijven scoren hoog door afwezigheid van data.
7. Er is geen controle op de score zelf: we weten niet hoe goed hij voorspelt.

### A2. Acht verbeterlijnen

**1. Betere en toegestane bronnen (eerste prioriteit)**
- Trustpilot Business API of partnerfeed, Google Places API (beoordeling, aantal, nieuwste reviews), Kiyoh-partnerfeed. Dan is recentheid een berekening over honderden reviews in plaats van een steekproef van 20.
- ACM-, AP-, ILT-, NVWA-, DNB/AFM- en Kifid-persberichten als RSS, rechtspraak.nl via de ECLI-feed met inhoudelijke zoekopdracht (de huidige `q`-parameter werkt niet).
- Tegenpartijbronnen: Kassa, Radar, Tweakers, Consumentenbond als aparte feed met datum.
- Bronnenhiërarchie vastleggen: toezichthouder en rechter (tier 1), panelonderzoek (tier 1), nieuws met eigen onderzoek (tier 2), kop zonder bron (tier 3: telt niet mee).

**2. Reviewforensiek op reviewniveau**
Zodra de feeds er zijn: burstdetectie per dag en per week, vergelijking van het tijdstip van 5-sterren met campagnes, tekstovereenkomst (bijna-duplicaten, templates), reviewergeschiedenis (accounts met slechts één review, accounts die alleen tientallen 5-sterren achterlaten), taalpatronen en gegenereerde tekst, overlap van reviewers tussen concurrenten (concurrenten die elkaar bombarderen). Uitkomst: een nepkans per review en een gecorrigeerd gemiddelde, zoals ReviewMeta deed, maar met uitleg per aanwijzing. Eerst een label-set opbouwen uit bekende gevallen en academische data.

**3. IJking en terugtoetsen (de belangrijkste verbetering)**
- Maak een validatieset van onafhankelijke metingen (Consumentenbond, Keuze.nl, Test-Aankoop, YouGov, KiM, CBR-slaagpercentages, officiële bezorgcijfers).
- Meet hoe goed de Echte Score die voorspelt, versus ruwe sterren: rangcorrelatie en gemiddelde afwijking. Stel de gewichten (nu geschat) daarop af, op een deel van de data, en toets op de rest.
- Terugtoetsen in de tijd: voorspelt een lage score later een boete, datalek, faillissement of verlies van marktaandeel? Een jaar geschiedenis in `history/` is de start.
- Publiceer de nauwkeurigheid en de afwijkingen. Zonder dit is het een mening met rekenwerk.

**4. Eerlijker bewijs (dekking en vertekening)**
- Normaliseer gebeurtenissen per omvang: boete als deel van omzet, getroffenen als deel van klanten, storing in minuten per klant. Een boete van 6 miljoen weegt anders voor een landelijke bezorger dan voor een regionale rijschool.
- Dekking gelijktrekken: voor elk bedrijf dezelfde lijst bronnen met een vaste zoekopdracht, uitkomst "geen bevinding" vastgelegd en met datum. Een bedrijf zonder dekking krijgt geen schone-dossier-bonus.
- Entiteiten koppelen (merk, handelsnaam, KvK, dochter), zodat een datalek bij een logistiek partner of een buitenlandse dochter niet verkeerd wordt toegeschreven.
- Incidenten bundelen en elke gebeurtenis door twee personen (of agent en mens) laten beoordelen vóór publicatie; een log van wijzigingen.

**5. Eigen metingen**
- **Operationele cijfers** uit officiële bronnen: bezorgpercentages (ACM), punctualiteit (NS/ProRail), reactietijd klantenservice, oplossingspercentage klachten, storingsminuten.
- **Proefaankopen en proefvragen**: een vaste testvraag aan de klantenservice, een proefbestelling, een opzegtest (relevant bij sportscholen en abonnementen). Gemeten reactietijd en uitkomst. Klein beginnen met tien bedrijven en vaste scripts.
- **Een eigen consumentenpanel** met steekproef in plaats van zelfselectie: korte vragen na een echte aankoop, aankoopbewijs gecontroleerd, wisselende steekproef. Dit is het moeilijkst te manipuleren en vervangt het gat dat panelonderzoek nu laat. Kosten en privacy (AVG) zorgvuldig inschatten; starten met een proef van een paar honderd deelnemers rond een paar sectoren.

**6. Rechtvaardigheid per sector en per grootte**
- Per sector benchmarken (telecom, energie, bank, retail, horeca) en tonen als plaats en afstand tot sectorgemiddelde, niet alleen een absoluut cijfer.
- Kleine bedrijven: breder interval en duidelijke "te weinig gegevens"-status in plaats van een schijnbaar nauwkeurige score. Eventueel minimaal aantal reviews en minimale dekking voor een score.

**7. Kwaliteitsborging en transparantie**
- Reproduceerbaar: elke run bewaart invoer, versie van de methode en uitkomst; elke score is te herberekenen.
- Methode publiceren en laten beoordelen door een academicus of consumentenorganisatie; een wijzigingslog bij elke methodewijziging, met herberekening van oudere scores.
- Correctieverzoeken (recht van weerwoord) met termijn en openbare correctielijst; bugbounty voor aantoonbare datafouten.

**8. Werkwijze**
Wekelijkse run, review-wachtrij voor mensen (nieuwe gebeurtenissen, grote bewegingen, nieuwe bedrijven), alerts bij een sprong van meer dan één punt, een vaste taakverdeling tussen agent en mens.

### A3. Volgorde en ruwe inspanning

| Fase | Wat | Tijd (richtinggevend) | Afhankelijk van |
|---|---|---|---|
| 1 | Validatie van de 25 profielen tegen panelscores, gewichten bijstellen, nauwkeurigheid publiceren | 1 tot 2 weken | Niets nieuws |
| 1 | RSS-monitors ACM/AP/ILT/NVWA/Kifid en repareren van de rechtspraak-feed | 1 week | Niets |
| 1 | Normalisatie van gebeurtenissen per omvang, dekking gelijktrekken, entiteitenkoppeling | 2 weken | Niets |
| 2 | Google Places API en Trustpilot/Kiyoh-feeds aanvragen en koppelen | 2 tot 4 weken | Sleutels of partnerovereenkomst (kosten) |
| 2 | Reviewforensiek op reviewniveau | 3 tot 4 weken | Fase 2 feeds |
| 3 | Proefaankopen en proefvragen voor 10 bedrijven | 3 weken | Budget voor aankopen |
| 3 | Eigen panelproef rond 2 sectoren | 6 tot 8 weken | AVG-advies, deelnemers, kosten |
| 4 | Methode laten toetsen, publieke site, correctieproces | doorlopend | Juridische toets |

---

## Deel B: Wat bedrijven zelf kunnen doen om eerlijke scores te krijgen

De score volgt feiten. Bedrijven kunnen niets kopen dat de score omhoog duwt, maar ze kunnen wel **zorgen dat het beeld klopt** en **dat hun werkelijke prestaties verbeteren**.

### B1. Reviews eerlijk verzamelen
1. **Nodig alle klanten uit, of een echte willekeurige steekproef.** Geen selectie op tevredenheid ("gating"), ook niet impliciet via een vraag vooraf.
2. **Dezelfde uitnodiging voor iedereen**, na levering of dienstverlening, met hetzelfde tijdstip en dezelfde tekst.
3. **Geen beloningen** voor reviews, of anders voor alle uitkomsten gelijk en zichtbaar vermeld.
4. **Publiceer alle reviews**, ook negatieve. Verwijder alleen volgens een openbaar moderatiebeleid (smaad, spam, geen klant), met zichtbare reden.
5. **Verifieer dat de schrijver een klant is** (ordernummer, aankoopbewijs) en markeer dat. Dit is ook wat de ACM verwacht.
6. **Laat een onafhankelijke partij uitnodigingen versturen en reviews bewaren**, zodat achteraf te controleren is dat niets is weggelaten.
7. **Reageer op negatieve reviews met een oplossing**, niet met een standaardtekst, en meet het aandeel dat daadwerkelijk wordt opgelost.

### B2. Feiten openbaar maken
- Een vaste, maandelijkse pagina met **operationele cijfers**: bezorgpercentage op tijd, reactietijd klantenservice, oplossingspercentage klachten, aantal storingen en duur, aantal retouren en terugbetalingen.
- **Incidenten zelf melden** (datalek, storing) met oorzaak, omvang en herstel, in plaats van te wachten tot het nieuws is.
- Meedoen aan **onafhankelijke panelonderzoeken** en toestaan van proefaankopen.
- Voor elk **publicatieverzoek of gerechtelijke zaak** de bron noemen.

### B3. Doen wat de score werkelijk beweegt
De profielen laten zien waar het gat zit tussen sterren en werkelijkheid. Voorbeelden uit de data: klantenservice die moeilijk te bereiken is (telecom), fraudeafhandeling (reisplatforms), levering op tijd (bezorging), opzegprocedure (sportscholen), beveiliging van klantgegevens (datalekken). Eén meetbare verbetering per kwartaal werkt beter dan een campagne voor meer reviews.

### B4. Wat niet werkt of schaadt
Reviews kopen of laten schrijven door medewerkers, ruilen met andere bedrijven, alleen tevreden klanten uitnodigen, negatieve reviews wegjuridiseren, een score "optimaliseren" zonder verbetering. Dat is niet alleen onwenselijk, het valt onder het verbod op nepreviews en kan een boete opleveren.

---

## Deel C: Wat wij bedrijven kunnen bieden

**Spelregel: de score is niet te koop.** Een bedrijf kan de score niet kopen of verwijderen. Wij verkopen hulp om het beeld te laten kloppen en werkwijzen eerlijk te laten verlopen, nooit een hogere score.

### C1. Gratis voor elk bedrijf
- Profiel claimen, de volledige opbouw van de eigen score zien, bronnen en data inzien.
- **Recht van weerwoord en correctie** met een vaste termijn; fouten in gegevens worden openbaar hersteld.
- Een verbeterpagina: welke acties de score aantoonbaar verbeteren.

### C2. Eerlijke-Gegevens-programma (voorstel)
Een bedrijf levert gegevens aan via een **ondertekende, alleen-lezen feed** (bijvoorbeeld JSON): alle reviews, bezorgcijfers, klachtcijfers, storingen. Wij controleren steekproefsgewijs bij derden. Het effect op de score is beperkt tot wat het hoort te zijn: meer en beter controleerbare gegevens verkleinen de onzekerheidsband, en prestaties tellen mee zoals gemeten. Niveaus (voorstel):
- **Bronze**: reviewproces gedocumenteerd, moderatiebeleid openbaar.
- **Silver**: bovendien alle reviews via onafhankelijke partij, aankoopverificatie, maandelijkse operationele cijfers.
- **Gold**: bovendien externe audit, proefaankopen toegestaan en een steekproef-klanttevredenheidsmeting (zie C4).
De niveaus zijn een label op het **proces**, geen verhoging van de score.

### C3. Betaalde diensten, gescheiden van de score (voorstel)
| Dienst | Wat | Waarom het werkt |
|---|---|---|
| **Gat-analyse** | Rapport waar sterren en werkelijkheid uiteenlopen, met concrete oorzaken en acties | Vertaalt de scorebouw naar verbeteracties |
| **Eerlijke uitnodigingen** | Tool die alle klanten (of een steekproef) uitnodigt na een order, aankoop geverifieerd, doorgestuurd naar het platform van keuze | Lost gating en zelfselectie op, helpt bij de ACM-plicht |
| **Steekproef-klantmeting** | Wij vragen een willekeurige steekproef klanten drie korte vragen; resultaat openbaar als "steekproefscore" naast de reviewscore | Meest betrouwbare bron, ook voor kleine bedrijven met weinig reviews |
| **Reviewintegriteit-audit** | Controle van het reviewproces tegen ISO 20488 en ACM-richtlijnen | Zekerheid voor bedrijf en consument |
| **Bewaking** | Waarschuwing bij een burst van verdachte reviews (ook nepnegatieve bommen van concurrenten), bij nieuwe uitspraken en toezichtbesluiten | Beschermt tegen aanvallen en verrassingen |
| **Bewijspakket voor verwijdering** | Verzameling van aantoonbare nepreviews met bewijs, voor een melding bij het platform of de ACM | Praktische hulp bij echte aanvallen |
| **Sectorbenchmark** | Vergelijking met sectorgenoten en een tijdreeks | Maakt prioriteiten zichtbaar |

Prijzen nog niet bepaald; eerst met 3 tot 5 proefbedrijven testen (richting: basis gratis, diensten per bedrijf en per jaar, kleine bedrijven laag instap).

### C4. Onafhankelijkheid (voorwaarde voor vertrouwen)
- Score en dienstverlening zijn organisatorisch gescheiden (aparte werkwijze, geen gedeelde mensen die de score beoordelen en tegelijk de klant bedienen).
- Een openbare **prijs- en belangenlijst**: welke bedrijven betalen voor wat; nooit korting of premium die van de score afhangt.
- Een ethische commissie of externe toetser met zeggenschap over de methode; wijzigingen alleen via een publiek wijzigingslog.
- Geen verkoop van individuele reviewergegevens; AVG-conform.
- Het bedrijf mag feiten bestrijden maar niet verwijderen; een beoordeelde fout wordt openbaar hersteld.

---

## Deel D: Risico's

| Risico | Mitigatie |
|---|---|
| **Smaad en onjuiste feiten** | Alleen gebeurtenissen met bron en datum, tier-1 bronnen voor zwaar nieuws, twee-ogen-controle, correctieproces, formulering als indicatie |
| **Gezien als reviewplatform** (dan gelden Omnibus-plichten) | Wij publiceren scores en feiten, geen eigen reviews, tenzij we het panel openen; juridisch laten toetsen |
| **Gebruiksvoorwaarden van platforms** (scrapen) | Alleen API's en toegestane feeds; Trustpilot en Google formeel aanvragen |
| **Belangenconflict door betaalde diensten** | Sectie C4, externe toetser, aparte organisatie voor de score |
| **Gaming van de score** | Alleen controleerbare, openbare bronnen; methode transparant maar met geheime detectieparameters; terugtoetsen op bekende gevallen |
| **AVG** (panel, reviewergegevens) | Geen persoonsgegevens van reviewers tonen; panel op toestemming; verwerkersovereenkomsten |
| **Schijnzekerheid bij weinig data** | Brede band, "te weinig gegevens"-status, minimale dekking voor een score |
| **Onjuiste ijking** | Terugtoets en publiceren van afwijkingen |

---

## Deel E: Volgende stappen en open beslissingen

1. **Zonder externe input uit te voeren**: validatie van de 25 profielen tegen de beschikbare panelscores, gewichten bijstellen, normalisatie per omvang (fase 1, 2 tot 3 weken). 
2. **Beslissing**: API-toegang aanvragen bij Trustpilot, Google (Places) en Kiyoh? Dit kost geld en een aanvraagproces; zonder dit blijft recentheid zwak.
3. **Beslissing**: proefbedrijven voor het Eerlijke-Gegevens-programma. Voorstel: 3 tot 5 vriendelijke bedrijven uit het eigen netwerk (bijvoorbeeld lokale ondernemers of bestaande klanten), met toestemming en uitleg dat de score niet te koop is.
4. **Juridisch advies**: kort advies over smaadrisico, Omnibus-positie en AVG vóór enige publicatie.
5. **Besluit over onafhankelijkheid**: besluiten of de score en de diensten organisatorisch gescheiden zijn vanaf het begin (aanbevolen), en wie de externe toetser wordt.
