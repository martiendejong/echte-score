"""Statusbepaling voor een Open Dossier-audit (deterministisch, zodat een tweede beoordelaar hetzelfde uitkomt).

Regels (v0.1):
- Een knock-outcriterium met adverse=True (gedocumenteerde overtreding) geeft altijd 'Voldoet niet aan de kerncriteria'.
- Open Dossier: alle toepasselijke kerncriteria 'aangetoond', behalve hooguit 2 'verklaard'.
- Open Dossier met verbeterpunten: geen kerncriterium 'niet aangetoond' en hooguit 30% van de kerncriteria niet volledig aangetoond.
- Anders: Voldoet niet aan de kerncriteria.
Domeinniveau: onvoldoende (<0,4), basis (<0,7), gevorderd (<0,9), voorbeeldig (>=0,9 met alle kern aangetoond).
"""
from datetime import date, timedelta
from .criteria import CRITERIA, BY_ID, DOMAINS, applicable

STATUS_OK = "Open Dossier"
STATUS_IMPROVE = "Open Dossier met verbeterpunten"
STATUS_FAIL = "Voldoet niet aan de kerncriteria"

WEIGHT = {"aangetoond": 1.0, "verklaard": 0.5, "gedeeltelijk": 0.5, "niet aangetoond": 0.0}

def level_of(case, cid):
    """Een criterium zonder beoordeling telt als 'niet aangetoond' voor de score, maar blokkeert publicatie (zie incomplete)."""
    e = case.get("criteria", {}).get(cid) or {}
    lv = e.get("level")
    return "niet aangetoond" if lv in (None, "niet beoordeeld") else lv

def unassessed(case):
    return [x["id"] for x in applicable(case.get("sector_module", "webwinkel"))
            if (case.get("criteria", {}).get(x["id"]) or {}).get("level") in (None, "niet beoordeeld")]

def evaluate(case):
    module = case.get("sector_module", "webwinkel")
    crit = applicable(module)
    kern = [x for x in crit if x["kind"] == "K"]
    knock = [x["id"] for x in crit if x["knockout"] and (case.get("criteria", {}).get(x["id"]) or {}).get("adverse")]
    not_full = [x["id"] for x in kern if level_of(case, x["id"]) != "aangetoond"]
    declared = [x["id"] for x in kern if level_of(case, x["id"]) == "verklaard"]
    missing = [x["id"] for x in kern if level_of(case, x["id"]) == "niet aangetoond"]
    partial_or_other = [i for i in not_full if i not in declared]
    if knock:
        status = STATUS_FAIL
        reason = "Knock-out door gedocumenteerde overtreding bij " + ", ".join(knock) + "."
    elif not not_full or (not partial_or_other and len(declared) <= 2):
        status = STATUS_OK
        reason = "Alle toepasselijke kerncriteria zijn aangetoond" + (f" (hooguit twee verklaard: {', '.join(declared)})." if declared else ".")
    elif not missing and len(not_full) <= max(1, round(0.30 * len(kern))):
        status = STATUS_IMPROVE
        reason = f"{len(not_full)} van {len(kern)} kerncriteria zijn niet volledig aangetoond ({', '.join(not_full)}); geen kerncriterium ontbreekt."
    else:
        status = STATUS_FAIL
        reason = (f"Kerncriteria ontbreken ({', '.join(missing)})." if missing else
                  f"{len(not_full)} van {len(kern)} kerncriteria zijn niet volledig aangetoond (meer dan 30%).")
    domains = {}
    for dom, name in DOMAINS.items():
        cs = [x for x in crit if x["domain"] == dom]
        if not cs:
            continue
        score = sum(WEIGHT[level_of(case, x["id"])] for x in cs) / len(cs)
        allk = all(level_of(case, x["id"]) == "aangetoond" for x in cs if x["kind"] == "K")
        lv = "onvoldoende" if score < 0.4 else "basis" if score < 0.7 else "gevorderd" if score < 0.9 or not allk else "voorbeeldig"
        domains[dom] = dict(name=name, score=round(score, 2), level=lv)
    ad = case.get("audit_date")
    valid_until = recheck = None
    if ad and status != STATUS_FAIL:
        d0 = date.fromisoformat(ad)
        valid_until = d0.replace(year=d0.year + 1).isoformat() if not (d0.month == 2 and d0.day == 29) else date(d0.year + 1, 2, 28).isoformat()
        if status == STATUS_IMPROVE:
            recheck = (d0 + timedelta(days=183)).isoformat()
    return dict(status=status, reason=reason, unassessed=unassessed(case), knockouts=knock, kern_total=len(kern), kern_not_full=not_full,
                domains=domains, valid_until=valid_until, recheck_by=recheck)

def apply_suggestions(case, overwrite=False):
    """Neem testuitkomsten over als voorstel voor het criterium (een auditor moet ze beoordelen en kan ze aanpassen)."""
    case.setdefault("criteria", {})
    for cid, t in (case.get("tests") or {}).items():
        e = case["criteria"].setdefault(cid, {})
        if overwrite or "level" not in e or e.get("auto"):
            e["level"] = t["suggested_level"]
            e["adverse"] = bool(t.get("adverse"))
            e["finding"] = t["note"]
            e["auto"] = True
            e.setdefault("evidence", ["gegevenstest"])
    return case
