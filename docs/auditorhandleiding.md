# Open Dossier: auditorhandleiding (concept v0.1)

Voor wie een audit uitvoert. Alles wat hier staat is een concept dat met de pilots wordt getoetst. De criteria staan in `audit/criteria.py`, de statusregels in `audit/engine.py`.

## Voor je begint
1. **Onafhankelijkheid controleren.** Heb je dit bedrijf in de afgelopen twaalf maanden geadviseerd, of heb je een belang, een relatie of een geschenk ontvangen? Leg dat vast in het belangenregister (`docs/belangen-en-onafhankelijkheid.md`). Zo ja: niet doen.
2. **Overeenkomst getekend** (`docs/overeenkomst-concept.md`), met vaste vergoeding en **publicatieplicht**. Zonder getekende overeenkomst geen gegevens aanvragen.
3. **Start melden in het register**: `python -m audit.cli start <slug>`. Vanaf dat moment is het traject openbaar zichtbaar als "Audit gestart".

## Werkwijze
1. `python -m audit.cli init <slug> "<bedrijf>" --module webwinkel` (modules: webwinkel, abonnement, lokale_dienst, platform).
2. **Intake** met `docs/intake-vragenlijst.md`; omvang en periode vastleggen in `case.json` (`scope`).
3. **Gegevens aanvragen** (CSV, geanonimiseerd, zie `audit/tests.py` voor de kolommen): orders, uitnodigingen, reviews, verwijderlog, platformexport. Alleen wat nodig is; klant-ID's gehasht; bewaar niets buiten `audit/cases/<slug>/data/` en verwijder het na afronding.
4. **Tests draaien**: `python -m audit.cli tests <slug>`. De uitkomst is een **voorstel** voor het niveau per criterium (A1, A2, A4, A5, A6, A9). Jij beoordeelt het: een test kan een afwijking vinden die een goede verklaring heeft (bijvoorbeeld een seizoenspiek). Bespreek elke afwijking met het bedrijf voordat je conclusies trekt.
5. **Handmatige criteria** invullen in `case.json` (`criteria`): `level`, `finding` (feit met bron en datum, geen oordeel), `evidence` (lijst van documenten, tests of interviews).
   - **aangetoond**: je hebt het zelf getest of onafhankelijk geverifieerd.
   - **verklaard**: alleen een verklaring of document van het bedrijf zelf.
   - **gedeeltelijk**: voldoet in een deel van de gevallen (noem het aandeel).
   - **niet aangetoond**: geen bewijs. Gebruik `adverse: true` alleen bij een **gedocumenteerde overtreding** van een knock-outcriterium (A2, A9, E2), niet bij ontbrekend bewijs.
6. **Proeftests van buiten naar binnen** (waar van toepassing): proefbestelling (D1), proefopzegging (D3), proefvraag aan de klantenservice (C4), controle van openbare cijfers (B1, B3, E1) tegen onze Echte Score-bronnen. Leg elke test vast met datum, wat je deed en wat er gebeurde.
7. **Interviews** met de verantwoordelijken (G1, A9). Geen opnames zonder toestemming.
8. **Verbeterpunten** opschrijven (`improvements`), met criterium, concrete actie en termijn.
9. `python -m audit.cli evaluate <slug>` bekijkt de status. Staat er `unassessed`, dan zijn er criteria zonder beoordeling en is publicatie geblokkeerd.

## Hoor en wederhoor
1. Stuur het **conceptrapport** (feiten, bevindingen, status) naar het bedrijf. Termijn: 10 werkdagen.
2. Het bedrijf mag **feiten corrigeren** met bewijs; een gecorrigeerd feit wordt verwerkt en gedocumenteerd. **Oordelen en niveaus worden niet onderhandeld.**
3. De reactie van het bedrijf komt in `company_response` en wordt onverkort gepubliceerd (met een redelijke lengtegrens van 300 woorden; langere reacties als bijlage).

## Tweede beoordeling vóór publicatie
Een tweede auditor die niet aan het traject werkte, controleert:
- Staat elke bevinding op een feit met bron?
- Komt het niveau overeen met de definitie?
- Is elke knock-out gedocumenteerd, en elke "aangetoond" echt door ons getest?
- Zijn alle verbeterpunten concreet en kunnen ze worden gecontroleerd?
- Klopt de status met `evaluate`? Een afwijking van de engine moet schriftelijk worden gemotiveerd.
- Is er geen klantdata of persoonsgegevens in het publieke rapport?
Daarna (bij twijfel of bij een negatieve status) gaat het dossier naar de **toetsingscommissie**.

## Publiceren
`python -m audit.cli publish <slug>` schrijft het openbare rapport (`register/rapporten/`), de badge met QR (`register/badges/`), de statusfeed (`register/status/`), het vertrouwelijke rapport (`audit/cases/<slug>/vertrouwelijk-rapport.md`) en de registervermelding. Publicatie volgt **ongeacht de uitkomst**.

## Na publicatie
- **6 maanden**: hercontrole van de verbeterpunten (bij "met verbeterpunten").
- **12 maanden**: nieuwe audit; het label vervalt automatisch op de einddatum.
- **Tussentijds** bij een boete, datalek, burst van reviews of een nieuwe uitspraak. Bij schending van de voorwaarden: intrekken met openbare reden (`withdraw`/nieuwe publicatie).
- **Correctieverzoeken** binnen 14 dagen volgens `docs/bezwaar-en-correctieprocedure.md`.

## Wat je nooit doet
- Een criterium op "aangetoond" zetten zonder zelf getest of onafhankelijk geverifieerd te hebben.
- Het woord "eerlijk" gebruiken voor een bedrijf; schrijf wat getest is.
- Gegevens van klanten kopiëren, mailen of bewaren buiten de afgesproken plek.
- Een traject stilzwijgend laten verdwijnen: afbreken gaat via `withdraw` met reden en blijft in het register.
- Advies geven aan een bedrijf dat je (binnen twaalf maanden) auditeert of hebt geauditeerd.
