# Verwerkersovereenkomst: uitgangspunten (CONCEPT, bijlage D)

> Concept. Geen juridisch advies. Een jurist of de functionaris gegevensbescherming moet de definitieve overeenkomst opstellen. Doel: de auditor ziet zo min mogelijk persoonsgegevens.

## Rolverdeling
- Het Bedrijf is **verwerkingsverantwoordelijke** voor klantgegevens. De Auditor is **verwerker** voor de duur van de audit.

## Dataminimalisatie (belangrijkste maatregel)
- Het Bedrijf levert **geanonimiseerde of gehashte** gegevens: order-ID en klant-ID als hash (SHA-256 met een zout dat bij het Bedrijf blijft), geen namen, adressen, e-mailadressen of telefoonnummers.
- Alleen de velden die de tests nodig hebben (zie `audit/tests.py`): order-ID, datum, bedrag, retour, klacht, vertraging, uitnodigingsdatum, reviewtekst, beoordeling, reviewer-ID (hash).
- Reviewteksten kunnen persoonsgegevens bevatten. Waar dat een risico is, levert het Bedrijf de tekst zonder namen of de tekst als hash voor de duplicaattest (hash van genormaliseerde tekst), tenzij de test inhoudelijke analyse vereist.

## Beveiliging en bewaring
- Gegevens worden **versleuteld** overgedragen en opgeslagen (afgeschermde map, alleen de auditor en tweede beoordelaar).
- Geen gegevens in e-mail, chat of publieke clouddiensten.
- Verwijdering **uiterlijk [30] dagen na afronding** (of eerder op verzoek). Bewijs van verwijdering op verzoek.
- Het openbare rapport bevat alleen aggregaten.

## Verder
- Geen subverwerkers zonder voorafgaande toestemming.
- Melding van een datalek binnen [24] uur aan het Bedrijf.
- Medewerking aan verzoeken van betrokkenen en aan audits van het Bedrijf bij de Auditor.
- Geheimhouding voor alle betrokken medewerkers.
- Voor een eigen consumentenpanel (latere fase) is een aparte AVG-beoordeling nodig (toestemming, doelbinding, bewaartermijn).
