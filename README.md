# Echte Score en Open Dossier

Een **experiment** voor een eerlijker oordeel dan het gemiddelde aantal sterren op Google of Trustpilot, en voor een onafhankelijke audit van hoe open een bedrijf is over reviews, klachten en prestaties. Status: concept, werkend prototype, niet af.

> **Geen echte bedrijfsdata in deze repo.** Alle bedrijven in de demo zijn fictief. Het onderzoek naar echte bedrijven staat bewust niet in git: het bevat beweringen over benoemde bedrijven die eerst juridisch getoetst en voorzien van hoor en wederhoor moeten worden voordat ze openbaar worden. Zie `PLAN_VERVOLG.md`, deel D.

## Wat zit erin

| Onderdeel | Waar | Wat het doet |
|---|---|---|
| **Echte Score** (van buiten naar binnen) | `score.py`, `build.py`, `collect.py`, `RESEARCH_BRIEF.md` | Combineert gecorrigeerde reviews (recentheid, aantal, polarisatie, uitnodigingsbeleid), onafhankelijk panelonderzoek, gebeurtenissen (toezicht, rechters, datalekken) en gemeenschap tot een score met onzekerheidsband en zekerheid |
| **Open Dossier** (van binnen naar buiten) | `audit/`, `docs/` | Auditgereedschap: criteriacatalogus, gegevenstests (selectie bij uitnodigen, aankoopkoppeling, scheve verwijdering, pieken en duplicaten), statusmotor, rapporten, register en conceptdocumenten (overeenkomst, intake, directieverklaring, bezwaarprocedure) |
| **Applicatie** (lokaal) | `app/` | FastAPI + Jinja2 + SQLite: overzicht, profielen, vergelijken, register, methode, API, meldingen en een beheergedeelte (alleen vanaf 127.0.0.1) |
| Plannen | `PLAN.md`, `PLAN_VERVOLG.md`, `AUDIT_PLAN.md` | Methode, hoe het beter kan, en het auditconcept met reuse-onderzoek en risico's |

## Snel starten

```
pip install -r requirements.txt
python scripts/setup_demo.py        # fictieve demo-data, scores, demo-audits en pagina's
python -m uvicorn app.main:app --host 127.0.0.1 --port 8793
```

Open <http://127.0.0.1:8793>. Controles: `python -m audit.test_audit` en `python -m app.test_app`.

Eigen onderzoek: zet bedrijven in `config/companies.local.json` (voorbeeld: `config/companies.example.json`), verzamel open data met `python collect.py <slug>`, laat het onderzoek schrijven volgens `RESEARCH_BRIEF.md` naar `data/<slug>.json` en draai `python score.py`. Auditgereedschap: zie `audit/README.md`.

## Belangrijke kanttekeningen

- De scores zijn **indicaties** met gekozen, nog niet geijkte gewichten. De eerste stap voor een volgende versie is terugtoetsen tegen onafhankelijke panelonderzoeken (zie `PLAN_VERVOLG.md`).
- Recentheid hangt van een kleine steekproef af zolang Trustpilot- en Google-API's niet gekoppeld zijn. Dat vraagt licentie of sleutels.
- De juridische concepten in `docs/` zijn **geen advies** en moeten door een jurist worden getoetst.
- Een Open Dossier is een label op openheid en controleerbaarheid, geen oordeel over kwaliteit of "eerlijkheid" van een bedrijf.

## Licentie

Nog niet gekozen: tot dan zijn alle rechten voorbehouden. De code is hier zichtbaar zodat het project later kan worden voortgezet.
