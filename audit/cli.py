"""Open Dossier: opdrachtregel voor auditors.

python -m audit.cli demo                         genereer fictieve demo-audits en publiceer ze in register/
python -m audit.cli init <slug> "<bedrijf>" [--module webwinkel]   maak een leeg dossier
python -m audit.cli start <slug>                 zet 'Audit gestart' in het openbare register (verplicht bij start)
python -m audit.cli tests <slug>                 draai gegevenstests op audit/cases/<slug>/data/*.csv
python -m audit.cli evaluate <slug>              bepaal status en domeinprofiel uit case.json
python -m audit.cli publish <slug>               schrijf rapport, badge, statusfeed en registervermelding
python -m audit.cli withdraw <slug> "<reden>"    markeer een traject als niet afgerond (blijft in het register)
"""
import argparse, json, os, sys
from . import tests as T
from .engine import apply_suggestions, evaluate
from .report import CASES, publish, load_register, save_register, upsert

def path(slug):
    return os.path.join(CASES, slug, "case.json")

def load(slug):
    return json.load(open(path(slug), encoding="utf-8"))

def save(case):
    os.makedirs(os.path.join(CASES, case["slug"]), exist_ok=True)
    json.dump(case, open(path(case["slug"]), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

def main(argv=None):
    ap = argparse.ArgumentParser(prog="audit")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("demo")
    p = sub.add_parser("init"); p.add_argument("slug"); p.add_argument("company"); p.add_argument("--module", default="webwinkel")
    for name in ("start", "tests", "evaluate", "publish"):
        p = sub.add_parser(name); p.add_argument("slug")
    p = sub.add_parser("withdraw"); p.add_argument("slug"); p.add_argument("reason")
    a = ap.parse_args(argv)

    if a.cmd == "demo":
        from .demo import run
        for slug, r in run().items():
            print(f"{slug:22} {r['status']:40} {r['reason']}")
    elif a.cmd == "init":
        case = dict(slug=a.slug, company=a.company, sector_module=a.module, scope=[], auditor="", second_reviewer="", audit_date=None,
                    criteria={}, improvements=[], company_response=None, auditor_notes="")
        os.makedirs(os.path.join(CASES, a.slug, "data"), exist_ok=True)
        save(case)
        print("dossier aangemaakt:", path(a.slug), "(zet aangeleverde CSV's in data/)")
    elif a.cmd == "start":
        case = load(a.slug)
        case["started"] = case.get("started") or __import__("datetime").date.today().isoformat()
        save(case)
        items = upsert(load_register(), dict(slug=a.slug, company=case["company"], status="Audit gestart", started=case["started"], completed=None,
                                             valid_until=None, scope=", ".join(case.get("scope", [])), report=None, fictief=bool(case.get("fictief"))))
        save_register(items)
        print("in het register gezet als 'Audit gestart'")
    elif a.cmd == "tests":
        case = load(a.slug)
        case["tests"] = T.run_all(os.path.join(CASES, a.slug, "data"))
        apply_suggestions(case)
        save(case)
        for k, t in case["tests"].items():
            print(f"{k}: {t['suggested_level']:16} {'ADVERSE ' if t.get('adverse') else ''}{t['note']}")
    elif a.cmd == "evaluate":
        r = evaluate(load(a.slug))
        print(json.dumps(r, indent=1, ensure_ascii=False))
    elif a.cmd == "publish":
        case = load(a.slug)
        r = evaluate(case)
        publish(case, r)
        print("gepubliceerd:", r["status"])
    elif a.cmd == "withdraw":
        case = load(a.slug)
        items = upsert(load_register(), dict(slug=a.slug, company=case["company"], status="Niet afgerond: " + a.reason, started=case.get("started"),
                                             completed=None, valid_until=None, scope=", ".join(case.get("scope", [])), report=None, fictief=bool(case.get("fictief"))))
        save_register(items)
        print("traject staat in het register als niet afgerond")

if __name__ == "__main__":
    main()
