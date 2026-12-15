"""Eenvoudige controles op statistiek, statusregels en detectie. Draai: python -m audit.test_audit"""
import json, os, random, tempfile
from .stats import two_prop_z, wilson, median, mad
from .engine import evaluate, STATUS_OK, STATUS_IMPROVE, STATUS_FAIL
from .criteria import applicable
from . import tests as T
from .demo import generate

def case_with(levels, module="webwinkel", adverse=()):
    kern = [x["id"] for x in applicable(module)]
    crit = {cid: dict(level="aangetoond") for cid in kern}
    for cid, lv in levels.items():
        crit[cid] = dict(level=lv)
    for cid in adverse:
        crit[cid]["adverse"] = True
    return dict(sector_module=module, criteria=crit, audit_date="2026-12-15")

def test_stats():
    z, p = two_prop_z(50, 100, 50, 100)
    assert abs(z) < 1e-9 and p > 0.99
    z, p = two_prop_z(80, 100, 20, 100)
    assert p < 1e-10
    lo, hi = wilson(50, 100)
    assert 0.39 < lo < 0.41 and 0.59 < hi < 0.61
    assert median([1, 2, 3]) == 2 and mad([1, 2, 3, 4, 100]) == 1

def test_status_rules():
    assert evaluate(case_with({}))["status"] == STATUS_OK
    assert evaluate(case_with({"E2": "verklaard", "G3": "verklaard"}))["status"] == STATUS_OK          # hooguit twee verklaard
    assert evaluate(case_with({"E2": "verklaard", "G3": "verklaard", "F1": "verklaard"}))["status"] == STATUS_IMPROVE
    assert evaluate(case_with({"A4": "gedeeltelijk", "B1": "gedeeltelijk"}))["status"] == STATUS_IMPROVE
    assert evaluate(case_with({"A1": "niet aangetoond"}))["status"] == STATUS_FAIL                       # ontbrekend kerncriterium
    r = evaluate(case_with({"A2": "niet aangetoond"}, adverse=("A2",)))
    assert r["status"] == STATUS_FAIL and r["knockouts"] == ["A2"]                                    # knock-out
    assert evaluate(case_with({"A7": "niet aangetoond"}))["status"] == STATUS_OK                         # aanvullend telt niet voor de status
    r = evaluate(case_with({"A4": "gedeeltelijk"}))
    assert r["valid_until"] == "2027-12-15" and r["recheck_by"] is not None
    assert evaluate(case_with({"A1": "niet aangetoond"}))["valid_until"] is None

def test_publish_blocked_when_unassessed():
    from .report import publish
    case = dict(slug="x", company="X", sector_module="webwinkel", criteria={}, audit_date="2026-12-15")
    r = evaluate(case)
    assert r["unassessed"]
    try:
        publish(case, r)
        assert False, "publicatie had geblokkeerd moeten zijn"
    except ValueError:
        pass

def test_detection():
    with tempfile.TemporaryDirectory() as tmp:
        generate(tmp, "scheef", seed=3, n_orders=8000)
        res = T.run_all(tmp)
        assert res["A2"]["adverse"] and res["A2"]["suggested_level"] == "niet aangetoond"
        assert res["A9"]["bursts"] and res["A9"]["recurring_all_five_star"] > 0
    with tempfile.TemporaryDirectory() as tmp:
        generate(tmp, "voorbeeld", seed=3, n_orders=8000)
        res = T.run_all(tmp)
        assert res["A2"]["suggested_level"] == "aangetoond" and not res["A2"]["adverse"]
        assert res["A9"]["suggested_level"] == "aangetoond"
        assert 0.88 < res["A1"]["coverage"] < 0.95

if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
