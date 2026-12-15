"""Gegevenstoegang voor de applicatie: leest data/*.json en data/_scores.json (met mtime-cache) en voert pijplijnstappen uit."""
import contextlib, io, json, os, re, subprocess, sys, time
from datetime import datetime

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data")
SLUG = re.compile(r"^[a-z0-9][a-z0-9-]{1,60}$")

SECTORS = {"supermarkt": "Supermarkten", "retail_online": "Webwinkels", "retail_fysiek": "Winkels", "telecom": "Telecom", "energie": "Energie",
           "bank": "Banken", "vervoer": "Vervoer", "sport": "Sport", "bezorging": "Bezorging", "reizen": "Reizen", "marktplaats": "Marktplaatsen",
           "hosting": "Hosting", "rijschool": "Rijscholen", "toerisme": "Toerisme en horeca", "horeca": "Horeca"}

_cache = {}

def _load(path):
    try:
        m = os.path.getmtime(path)
    except OSError:
        return None
    hit = _cache.get(path)
    if hit and hit[0] == m:
        return hit[1]
    with open(path, encoding="utf-8") as f:
        v = json.load(f)
    _cache[path] = (m, v)
    return v

def scores():
    return _load(os.path.join(DATA, "_scores.json")) or {}

def company(slug):
    if not SLUG.match(slug or ""):
        return None
    return _load(os.path.join(DATA, slug + ".json"))

def all_companies():
    """Alle bedrijven (ook concept) met hun score als die er is."""
    sc = scores()
    out = []
    for fn in sorted(os.listdir(DATA)):
        if fn.endswith(".json") and not fn.startswith("_") and SLUG.match(fn[:-5]):
            d = _load(os.path.join(DATA, fn))
            if d:
                out.append(dict(slug=d["slug"], company=d["company"], sector_key=d.get("sector_key"), sector=SECTORS.get(d.get("sector_key"), d.get("sector_key") or ""),
                                draft=bool(d.get("draft")), collected_on=d.get("collected_on"), score=sc.get(d["slug"]), data=d))
    return out

def ranked():
    return [c for c in all_companies() if c["score"]]

def sector_name(key):
    return SECTORS.get(key, key or "")

# ------------------------------------------------------------------ pijplijn
def run_scoring():
    sys.path.insert(0, HERE)
    import importlib, score
    importlib.reload(score)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        score.main()
    _cache.clear()
    return buf.getvalue()

def rebuild_static():
    sys.path.insert(0, HERE)
    import importlib, build
    importlib.reload(build)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        build.main()
    return buf.getvalue()

def start_collect(slug):
    """Start collect.py op de achtergrond (maximaal een per bedrijf tegelijk). Geeft het logbestand terug."""
    log = os.path.join(DATA, "auto", f"_app_{slug}.log")
    pidf = log + ".pid"
    if os.path.exists(pidf):
        try:
            pid = int(open(pidf).read())
            if _alive(pid):
                return log, False
        except Exception:
            pass
    f = open(log, "w", encoding="utf-8")
    p = subprocess.Popen([sys.executable, os.path.join(HERE, "collect.py"), slug], cwd=HERE, stdout=f, stderr=subprocess.STDOUT)
    open(pidf, "w").write(str(p.pid))
    return log, True

def _alive(pid):
    try:
        out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}"], capture_output=True, text=True, timeout=5).stdout
        return str(pid) in out
    except Exception:
        return False

def collect_status(slug):
    log = os.path.join(DATA, "auto", f"_app_{slug}.log")
    pidf = log + ".pid"
    running = False
    if os.path.exists(pidf):
        try:
            running = _alive(int(open(pidf).read()))
        except Exception:
            pass
    text = open(log, encoding="utf-8", errors="replace").read()[-600:] if os.path.exists(log) else ""
    auto = os.path.join(DATA, "auto", slug + ".json")
    return dict(running=running, log=text, auto_date=datetime.fromtimestamp(os.path.getmtime(auto)).strftime("%d-%m-%Y %H:%M") if os.path.exists(auto) else None)

REQUIRED = ("company", "slug", "sector_key", "platforms", "independent_events", "community_sentiment", "data_quality")

def validate_research(d, slug=None):
    errs = []
    if not isinstance(d, dict):
        return ["Geen JSON-object."]
    for k in REQUIRED:
        if k not in d:
            errs.append(f"Ontbrekend veld: {k}")
    if not SLUG.match(str(d.get("slug", ""))):
        errs.append("Ongeldige slug (a-z, 0-9 en streepjes).")
    if slug and d.get("slug") != slug:
        errs.append("Slug komt niet overeen.")
    if not isinstance(d.get("platforms", []), list) or not isinstance(d.get("independent_events", []), list):
        errs.append("platforms en independent_events moeten lijsten zijn.")
    for e in d.get("independent_events", []) if isinstance(d.get("independent_events"), list) else []:
        if not isinstance(e, dict) or "severity" not in e or "summary" not in e:
            errs.append("Elke gebeurtenis heeft severity en summary nodig.")
            break
        if not isinstance(e["severity"], (int, float)) or not -3 <= e["severity"] <= 2:
            errs.append("severity moet tussen -3 en +2 liggen.")
            break
    return errs

def save_research(d):
    slug = d["slug"]
    p = os.path.join(DATA, slug + ".json")
    if os.path.exists(p):
        bdir = os.path.join(DATA, "_backup")
        os.makedirs(bdir, exist_ok=True)
        os.replace(p, os.path.join(bdir, f"{slug}-{int(time.time())}.json"))
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    _cache.clear()

def stub(slug, name, sector_key, domain=""):
    return dict(company=name, slug=slug, domain=domain, sector=SECTORS.get(sector_key, sector_key), sector_key=sector_key, country="NL",
                collected_on=datetime.now().strftime("%Y-%m-%d"), one_line_context="Nog niet onderzocht.", draft=True, platforms=[], panel_scores=[],
                independent_events=[], coverage=[], complaint_signals=[], community_sentiment=dict(direction=None, themes=[], sources=[]),
                review_integrity_flags=[], data_quality=dict(confidence="low", gaps=["Nog niet onderzocht"]))

def add_extra(slug, name, term):
    p = os.path.join(DATA, "companies_extra.json")
    cur = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    cur[slug] = [name, term or name, re.escape(term or name).replace("\\ ", " "), None]
    json.dump(cur, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
