# Open Dossier: auditgereedschap

Zie `../AUDIT_PLAN.md` (plan en criteria) en `../docs/auditorhandleiding.md` (werkwijze).

```
python -m audit.cli demo                      # fictieve demo-audits + register
python -m audit.cli init <slug> "<bedrijf>"   # nieuw dossier
python -m audit.cli start <slug>              # 'Audit gestart' in het register
python -m audit.cli tests <slug>              # gegevenstests op audit/cases/<slug>/data/*.csv
python -m audit.cli evaluate <slug>           # status en domeinprofiel
python -m audit.cli publish <slug>            # rapport, badge, statusfeed, register
python -m audit.cli withdraw <slug> "<reden>" # niet afgerond, blijft in het register
python -m audit.test_audit                    # controles
```

CSV's per audit (geanonimiseerd): orders, invites, reviews, removals, platform_export (kolommen in `tests.py`). Echte klantgegevens horen niet in git; `audit/cases/*/data/` is voor demodata of tijdelijk.
