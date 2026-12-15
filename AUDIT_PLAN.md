# Open Dossier: audit en transparantiecertificaat

Werknaam: **Open Dossier** (alternatieven: Eerlijk Gemeten, Echte Score Transparant). Peildatum 15 december 2026.

Idee in een zin: een bedrijf betaalt niet voor een hoog cijfer, maar voor een onafhankelijke audit van hoe open het is over reviews, klachten en prestaties. Wij publiceren het resultaat, **wat het ook is**.

## 1. Bestaande oplossingen (reuse-check)

| Wat | Dekt | Zwakte | Advies |
|---|---|---|---|
| **ISO 20488:2018** (online consumentenreviews: verzamelen, modereren, publiceren) | Principes en eisen voor het reviewproces, bevestigd in 2024 | Vrijwillig; volgens BSI kan een organisatie zelf aangeven dat ze voldoet. Een bestaand certificatieschema (TÜV, Kiwa, SGS) kon ik niet bevestigen | **Als technische ruggengraat gebruiken** voor domein A; de norm zelf inkopen en lezen |
| **Thuiswinkel Waarborg** (keurmerk webwinkels) | Wetgeving, financiële monitoring, veiligheidsscans, geschillencommissie. Volgens de Consumentenbond de uitzondering op keurmerken die door de keurmerkorganisatie zelf worden beoordeeld | Toont een logo en een ledenlijst, geen publiek auditrapport; alleen webwinkels | Niet concurreren op webwinkels: aanvullen met een publiek rapport en met reviewproces als focus |
| **Overige keurmerken en vertrouwenslabels** (Trusted Shops, Kiyoh Verified en dergelijke) | Vertrouwenslogo, vaak commerciële relatie | De Consumentenbond meldt dat de meeste webwinkelkeurmerken niet door een onafhankelijke partij worden gekeurd | Dat is de markttoets: onafhankelijk **en** met gepubliceerde bevindingen is ons verschil |
| **Assurance-opdrachten** (accountantswereld, zoals ISAE 3000) en **accreditatie** (RvA, ISO/IEC 17065 voor certificatie van processen) | Methode voor onafhankelijke beoordeling met gestandaardiseerde oordelen | Duur en traag; nog niet nodig voor start | **Principes overnemen** (onafhankelijkheid, bewijs, oordeelsvormen), accreditatie later of via een gecertificeerde partner (nog te verifiëren) |
| **B Corp en vergelijkbare audits** | Meer-domein transparantie-audit met openbare profielen | Breed (milieu, sociaal), geen reviews | Inspiratie voor opzet en openbaar register |

Conclusie: **zelf bouwen, op ISO 20488 en assurance-principes, met als onderscheid dat bevindingen openbaar worden.** Partnership met een geaccrediteerde certificeerder voor een officieel ISO 20488-certificaat is een later te onderzoeken optie.

## 2. Wat het product is

### 2.1 Onderscheid met de Echte Score

| | Echte Score | Open Dossier |
|---|---|---|
| Richting | Van buiten naar binnen: wat openbaar bekend is | Van binnen naar buiten: wij kijken in het bedrijf |
| Vraag | Hoe presteert het bedrijf waarschijnlijk? | Hoe open en controleerbaar is het over reviews, klachten en prestaties? |
| Betaling | Nooit | Een vaste vergoeding voor de audit, ongeacht de uitkomst |
| Uitkomst | Cijfer met onzekerheidsband | Status en profiel per domein, met rapport |
| Invloed op elkaar | Geen: een bedrijf kan hier niet voor betalen | Een Open Dossier verandert de score niet. Geverifieerde gegevens kunnen wel de onzekerheidsband verkleinen |

Beide staan naast elkaar op een profiel. **Transparant zijn over een slechte dienst blijft een slechte dienst**: dat moet de consument kunnen zien.

### 2.2 Uitkomst van een audit

Geen cijfer, maar een **status** en een **profiel**:

- **Open Dossier**: alle kerncriteria voldaan en aangetoond. Geldig 12 maanden.
- **Open Dossier met verbeterpunten**: kerncriteria voldaan, hooguit enkele gedeeltelijk; verbeterpunten met termijn; hercontrole binnen 6 maanden.
- **Voldoet niet aan de kerncriteria**: geen certificaat; het rapport wordt wel gepubliceerd.

Een **knock-out** bij criteria A2 (geen selectie op tevredenheid), A9 (geen nepreviews) of E2 (besluiten opgevolgd) betekent altijd de derde status, ook als de rest in orde is.

Per criterium een van vier niveaus: **aangetoond (getest)**, **verklaard (alleen verklaring of documenten)**, **gedeeltelijk**, **niet aangetoond**. Alleen "aangetoond" telt voor een kerncriterium.

Het publieke profiel toont de acht domeinen met een niveau (basis, gevorderd, voorbeeldig) naast het totaaloordeel. Bewust geen eindcijfer: het gaat om openheid en controleerbaarheid, niet om een rapportcijfer dat te koop lijkt.

### 2.3 Wat het bedrijf krijgt

- Volledig rapport met bevindingen en verbeterpunten (vertrouwelijk deel: details van tests en data).
- Openbaar rapport (samenvatting, criteriatabel, bewijsniveau, reactie van het bedrijf).
- Een vermelding in het **openbaar register** met status, datum, geldigheid en omvang.
- Een label met QR-code naar de live pagina; bij intrekking verdwijnt de status direct.
- Een machineleesbare statusfeed (JSON) die de Echte Score en derden kunnen lezen.

## 3. Criteriacatalogus (concept v0.1)

K = kern (moet aangetoond zijn), A = aanvullend. Niet alle domeinen gelden voor elke sector; modules per sector (webwinkel, abonnement, vervoer, lokale dienst).

### A. Reviewproces (basis: ISO 20488, Omnibus, ACM)
| # | Criterium | Test |
|---|---|---|
| A1 K | Uitnodiging bereikt alle klanten of een gedocumenteerde willekeurige steekproef | Uitnodigingslog naast orderlijst; dekkingspercentage |
| A2 K | Geen selectie op tevredenheid (knock-out) | Statistische toets: kans op uitnodiging versus retour, klacht, vertraging |
| A3 K | Geen beloning voor reviews, of gelijk en zichtbaar | Beleid, uitnodigingsteksten, steekproef |
| A4 K | Reviews zijn aan een aankoop gekoppeld en gemarkeerd | Steekproef van reviews tegen orders |
| A5 K | Openbaar moderatiebeleid met verwijderlog; negatieve reviews niet vaker verwijderd dan positieve | Logreview, vergelijking van verwijderpercentages |
| A6 K | Alle reviews gepubliceerd en bewaard volgens vastgelegde termijn | Vergelijking platformexport en eigen administratie |
| A7 A | Onafhankelijke derde verstuurt en bewaart | Contract, technische controle |
| A8 A | Eigen detectie van nepreviews en melding aan platform | Procesbeschrijving, voorbeelden |
| A9 K | Geen nepreviews, geen reviews door medewerkers of ruil (knock-out) | Patroonanalyse (bursts, duplicaten, reviewergeschiedenis), interviews, verklaring directie |

### B. Openheid van gegevens
| B1 K | Maandelijks gepubliceerde kernindicatoren (sectorspecifiek: bezorging op tijd, reactietijd, oplossingsratio, storingsminuten) | Controle van publicatie en brongegevens |
| B2 A | Machineleesbaar (feed) | Technische controle |
| B3 K | Incidenten (datalek, storing) openbaar gemeld met oorzaak, omvang, herstel | Incidentenlijst, controle tegen nieuws en meldingen |
| B4 A | Meetmethode gedocumenteerd | Documentatie |

### C. Klachten en herstel
| C1 K | Klachtenprocedure vindbaar, met termijn | Controle |
| C2 K | Responstijd en oplossingspercentage gemeten en gepubliceerd | Brongegevens, steekproef |
| C3 K | Aansluiting bij geschillencommissie waar van toepassing | Bewijs van aansluiting |
| C4 A | Proefvraag en proefklacht beantwoord binnen de toegezegde termijn | Onaangekondigde tests |

### D. Consumentenclaims en prijs
| D1 K | Totaalprijs vooraf, geen verborgen kosten | Proefbestelling |
| D2 K | Kortingsclaims juist (referentieprijs volgens Omnibus) | Prijshistorie, steekproef |
| D3 K | Opzeggen even makkelijk als afsluiten | Proefopzegging |
| D4 A | Duurzaamheidsclaims onderbouwd | Documenten |

### E. Naleving en toezicht
| E1 K | Openheid over lopende zaken en besluiten van ACM, AP of rechter, met opvolging | Register, controle tegen openbare bronnen |
| E2 K | Geen onopgevolgd besluit (knock-out) | Controle |
| E3 A | Intern nalevingsprogramma | Documenten |

### F. Gegevensbescherming en veiligheid
| F1 K | Heldere privacyverklaring en datalekprocedure; meldingen aan de AP tijdig | Documenten, incidentenlijst |
| F2 A | Onafhankelijke beveiligingstoets (ISO 27001, pentest) | Bewijs |

### G. Bestuur en toetsing
| G1 K | Eindverantwoordelijke benoemd voor reviews, klachten en cijfers | Organisatieoverzicht |
| G2 A | Jaarlijkse interne of externe toetsing van het reviewproces | Rapport |
| G3 K | Directieverklaring dat aangeleverde gegevens volledig zijn | Ondertekende verklaring |
| G4 A | Gegevens beschikbaar voor onafhankelijk onderzoek | Overeenkomst |

(Acht domeinen met sectormodules; de catalogus wordt getoetst met de pilots en met een externe toetser.)

## 4. Auditproces

1. **Intake en overeenkomst.** Omvang, vaste vergoeding vooraf, geen succesvergoeding, **verplichte publicatie van het resultaat**, toegang tot gegevens onder geheimhouding, verwerkersovereenkomst.
2. **Documentenonderzoek** (beleid, contracten, uitnodigingsteksten, moderatiebeleid).
3. **Gegevenstests** op orders, uitnodigingen, reviews en verwijderlogs (dekking, selectiviteit, bursts, aankoopverificatie, verwijderpercentages). Gegevens worden geminimaliseerd, versleuteld bewaard en na de audit verwijderd.
4. **Test van buiten naar binnen**: proefbestelling, proefvraag, proefopzegging, controle van openbare cijfers tegen onze Echte Score-bronnen.
5. **Interviews** met verantwoordelijken.
6. **Conceptrapport en hoor en wederhoor**: het bedrijf reageert binnen 10 werkdagen op feiten; correcties van feiten worden verwerkt, oordelen niet onderhandeld. De reactie komt in het openbare rapport.
7. **Tweede beoordeling** door een tweede auditor en de toetsingscommissie vóór publicatie.
8. **Publicatie** van rapport en registervermelding. Een bedrijf mag een gestart traject niet geruisloos stoppen: elk gestart traject staat in het register ("audit gestart", daarna uitkomst of "niet afgerond").
9. **Opvolging**: hercontrole na 6 en 12 maanden; tussentijdse herbeoordeling bij gebeurtenissen (boete, datalek, burst van reviews); intrekking met openbare reden bij schending.

## 5. Onafhankelijkheid (waarom iemand het gelooft)

- **Vaste vergoeding vooraf, geen succesvergoeding, geen korting bij een goede uitkomst.**
- **Publicatie is contractueel vastgelegd**, ook bij een slecht resultaat. Zonder dat is het een keurmerk dat alleen goed nieuws laat zien.
- **Openbaar register van alle gestarte audits**, ook de afgebroken.
- **Scheiding adviseren en auditen**: wie een bedrijf in een nulmeting heeft geadviseerd, controleert dat bedrijf de eerste twaalf maanden niet. De nulmeting is vertrouwelijk, geeft geen certificaat en bestaat als instap.
- **Rotatie van auditors** en tweede beoordeling.
- **Toetsingscommissie** met externe leden (consumentenorganisatie, academicus, ervaren auditor) met zeggenschap over criteria en bezwaren; bezwaarprocedure voor bedrijven.
- **Gescheiden van de Echte Score**: de score wordt nooit beïnvloed door betalingen; de Open Dossier-vergoeding krijgt een eigen boekhouding en wordt openbaar gemaakt.
- **Juridische vorm (te beslissen)**: een stichting als eigenaar van het schema, de criteria en het register, met een uitvoerende BV die de audits doet. Op termijn accreditatie (RvA) of samenwerking met een geaccrediteerde certificeerder.
- **Eerlijke naam en claim**: wij beweren niet dat een bedrijf "eerlijk" is, alleen wat getest is, wanneer en met welk resultaat. Elk label vermeldt omvang en datum.

## 6. Waarom een bedrijf het zou willen (en wat de grootste drempel is)

**Waarde**
- Aantoonbare naleving van de Omnibus-regels en de ACM-verwachtingen over reviews (verificatie, nepreviews, moderatie), en voorbereiding op de Digital Fairness Act.
- Vertrouwenssignaal voor consument, inkoper, verzekeraar en partner, met bewijs in plaats van een logo.
- Een concreet verbeterrapport: waar het proces lekt, welke tests faalden.
- Bescherming: als iemand claimt dat het bedrijf reviews stuurt of verbergt, ligt er een onafhankelijk onderzoek.

**Drempel: selectie.** Alleen bedrijven die zich veilig voelen doen mee. Mitigatie: openbaar register met gestarte audits, een lage instap voor kleine bedrijven, sectorcampagnes (bijvoorbeeld een lokale ondernemersgroep of branchevereniging), en een vertrouwelijke nulmeting als opstap.

## 7. Prijsstructuur (hypothese, nog te toetsen)

Kosten komen vooral uit auditoruren, tools, proefaankopen en reviews door de commissie. Richtlijn: een vast bedrag per omvang, eenmalig plus een lage jaarlijkse hercontrole.

| Omvang | Auditinspanning | Richtprijs eenmalig | Opmerking |
|---|---|---|---|
| Micro (tot 10 medewerkers) | 15 tot 25 uur, lichte test | 1.000 tot 2.000 euro | Pilots eerst tegen kostprijs of kosteloos met publicatieplicht |
| MKB | 40 tot 70 uur | 4.000 tot 10.000 euro | Inclusief gegevenstests en proefaankopen |
| Groot | 120 uur en meer | 20.000 tot 60.000 euro | Meerdere sectormodules, meer tests |

Een nulmeting kost ongeveer de helft. Dit zijn aannames, geen offertes: ze moeten met de eerste vijf pilots getest worden tegen werkelijke uren.

## 8. Risico's

| Risico | Mitigatie |
|---|---|
| Schijn van omkoopbaarheid (bedrijf betaalt de auditor) | Vaste vergoeding, publicatieplicht, register, rotatie, tweede beoordeling, toetsingscommissie, externe steekproeftoets |
| Misleidende claim bij consumenten ("certificaat = goed bedrijf") | Geen woorden als "eerlijk"; status met omvang en datum; naast het label altijd de Echte Score; juridische toetsing van de claims (ACM-regels voor keurmerken) |
| Smaad bij een negatief rapport | Feiten met bewijs, hoor en wederhoor, tweede beoordeling, formulering als bevinding; verzekering |
| Aansprakelijkheid als later iets mis blijkt | Duidelijke afbakening (omvang, periode, steekproef), beroepsaansprakelijkheidsverzekering, intrekkingsregels |
| Privacy van klantgegevens tijdens de audit | Data minimalisatie, versleuteling, geen opslag na afloop, verwerkersovereenkomst |
| Mislukt vertrouwen door een mislukte audit (een gecertificeerd bedrijf blijkt toch te sturen) | Tussentijdse controles, melding via klokkenluiders, publieke intrekking met reden, eigen onderzoek |
| Te weinig deelname | Pilots met bekende kleine bedrijven, branchevereniging, nulmeting als instap |
| Weinig kennis van norm | Norm aanschaffen, expert (auditor) aantrekken, partner met een geaccrediteerde certificeerder |

## 9. Pilot en volgorde

**Pilot (6 tot 8 weken):** drie tot vijf kleine bedrijven uit het eigen netwerk, kosteloos in ruil voor publicatieplicht en feedback, bijvoorbeeld lokale ondernemers uit een dorp of regio. Een bestaande klant van de uitvoerder gebruiken we alleen met uitdrukkelijke toestemming en duidelijke uitleg dat de uitkomst gepubliceerd wordt; de eerste audit gaat liever naar een neutraal bedrijf.

| Stap | Wat | Tijd |
|---|---|---|
| 1 | Criteria v0.1 laten toetsen door een externe expert; ISO 20488 aanschaffen en doorlopen | 2 weken |
| 2 | Testtools bouwen: dekking en selectiviteit van uitnodigingen, verwijderlog, bursts, aankoopverificatie; rapportsjabloon | 3 weken |
| 3 | Juridisch advies: claims, publicatieplicht, smaad, verwerkersovereenkomst | parallel |
| 4 | Drie tot vijf pilots uitvoeren, uren en kosten bijhouden | 6 tot 8 weken |
| 5 | Evalueren, criteria en prijs bijstellen, register en label openbaar maken | 2 weken |
| 6 | Toetsingscommissie en juridische vorm (stichting en BV) inrichten | parallel |

## 10. Gebouwd (15 december 2026)

Alles staat in deze repo. Niets is naar bedrijven verstuurd; alle voorbeelden zijn fictief en als zodanig gemarkeerd.

| Onderdeel | Waar | Wat het doet |
|---|---|---|
| Criteriacatalogus | `audit/criteria.py` | 30 criteria in 7 domeinen (K/A, knock-outs, sectormodules) |
| Gegevenstests | `audit/tests.py`, `audit/stats.py` | Dekking van uitnodigingen (A1), selectie op tevredenheid (A2, z-toets), aankoopkoppeling (A4), scheve verwijdering (A5), consistentie met het platform (A6), pieken, duplicaten en reviewergeschiedenis (A9) |
| Statusmotor | `audit/engine.py` | Deterministische status (Open Dossier, met verbeterpunten, voldoet niet), knock-outs, domeinprofiel, geldigheid en hercontrole; publicatie geblokkeerd bij onbeoordeelde criteria |
| Rapporten en register | `audit/report.py` | Openbaar rapport (HTML), vertrouwelijk rapport (Markdown), badge en QR (SVG), statusfeed (JSON), openbaar register |
| Opdrachtregel | `audit/cli.py` | `init`, `start`, `tests`, `evaluate`, `publish`, `withdraw`, `demo` |
| Demo met fictieve data | `audit/demo.py` | Twee fictieve audits (een schoon-met-verbeterpunten en een scheve webshop met selectie en piek) en een gestart traject |
| Controles | `audit/test_audit.py` | Statistiek, statusregels, detectie, blokkade bij onvolledig dossier (`python -m audit.test_audit`) |
| Koppeling met de Echte Score | `build.py` | Een profiel toont de Open Dossier-status als aparte regel als er een audit is; de score verandert niet |
| Documenten (concept) | `docs/` | Auditorhandleiding, overeenkomst met publicatieplicht, intake, directieverklaring, verwerkersuitgangspunten, bezwaarprocedure, belangen en onafhankelijkheid, pilotuitnodiging (niet verzonden) |

Voorbeeldrapporten: `register/rapporten/voorbeeld-webwinkel.html` (met verbeterpunten) en `register/rapporten/scheve-webshop.html` (voldoet niet). Register: `register/index.html`.

De juridische teksten zijn concepten voor een jurist, geen advies. De statistische drempels (90% dekking, 95% aankoopkoppeling, 5 punten verschil en p<0,01 voor selectie, 1,5 maal voor scheve verwijdering) zijn uitgangspunten die met de pilots moeten worden getoetst.

## 11. Open beslissingen

1. **Naam**: Open Dossier, of een alternatief?
2. **Publicatieplicht**: akkoord dat het resultaat altijd wordt gepubliceerd, ook als het slecht is (aanbevolen: zonder dit verliest het zijn waarde)?
3. **Juridische vorm**: stichting plus BV, of eerst alleen een BV met een externe toetsingscommissie?
4. **Pilotbedrijven**: wie benader je? Voorkeur: neutrale bedrijven, geen bestaande klanten.
5. **Expert en juridisch advies**: wie schakelen we in voor de criteria en voor de claims?
