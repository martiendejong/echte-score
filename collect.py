#!/usr/bin/env python3
"""Echte Score fase 2: geautomatiseerde dataverzameling uit open, toegestane bronnen.

Adapters (alleen publieke API's/feeds, vriendelijk tempo, cache in data/auto/):
  appstore : iTunes Search/Lookup API + Apple's openbare customer-reviews RSS (50 nieuwste reviews per pagina)
             -> echte recente score (90 dagen / 12 maanden), sterverdeling, burst- en duplicaatdetectie
  news     : Google News RSS per zoekterm -> kandidaat-gebeurtenissen met categorie en maandtelling
  courts   : rechtspraak.nl open data -> aantal uitspraken (juridische zichtbaarheid), geen oordeel
Niet geautomatiseerd (licentie of sleutel nodig, zie PLAN.md): Trustpilot (Business API), Google Places (API-sleutel),
Kiyoh (partnerfeed). Die velden worden door het onderzoeksproces handmatig met bron aangevuld.

Gebruik: python collect.py [slug ...]
"""
import json, os, re, sys, time, collections
import urllib.parse as up
from datetime import datetime, timezone, timedelta
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
AUTO = os.path.join(HERE, "data", "auto")
os.makedirs(AUTO, exist_ok=True)
H = {"User-Agent": "echte-score-research/0.2 (experiment; open data only)"}
NOW = datetime(2026, 12, 15, tzinfo=timezone.utc)

# Bedrijven die worden gevolgd: slug -> [naam, zoekterm voor de app, regex voor de verkopersnaam, extra nieuwsfilter].
# Lokaal onderhouden in config/companies.local.json (niet in git); zonder dat bestand geldt het voorbeeldbestand.
_cfg = os.path.join(HERE, "config", "companies.local.json")
if not os.path.exists(_cfg):
    _cfg = os.path.join(HERE, "config", "companies.example.json")
COMPANIES = {k: tuple(v) for k, v in json.load(open(_cfg, encoding="utf-8")).items()}

_extra = os.path.join(HERE, "data", "companies_extra.json")   # door de applicatie toegevoegde bedrijven
if os.path.exists(_extra):
    for _k, _v in json.load(open(_extra, encoding="utf-8")).items():
        COMPANIES[_k] = tuple(_v)

CATS = [  # (categorie, regex, voorgestelde ernst)
    ("boete", r"\bboete|beboet|bestuurlijke boete|sanctie", -2),
    ("datalek", r"datalek|gehackt|hack\b|cyberaanval|gegevens (gelekt|buitgemaakt)|lek\b", -2),
    ("rechtszaak", r"rechtbank|rechter|massaclaim|collectieve (actie|claim)|dagvaard|veroordeeld|hof\b", -1),
    ("toezichthouder", r"\bACM\b|autoriteit persoonsgegevens|\bAP\b|\bDNB\b|\bAFM\b|\bILT\b|toezichthouder|onderzoek naar", -1),
    ("storing", r"storing|uitval|plat\b|offline", -1),
    ("consumentenorganisatie", r"consumentenbond|kassa|radar|keuze\.nl|test-aankoop", 0),
    ("klachten", r"klacht|gedupeerd|boos|misleid|oplicht|fraude", -1),
    ("positief", r"beste|winnaar|award|hoogste score|tevredenst|uitgeroepen", 1),
]

def get(url, **kw):
    for i in range(3):
        try:
            r = requests.get(url, headers=H, timeout=25, **kw)
            if r.status_code == 200:
                return r
            if r.status_code in (403, 429):
                time.sleep(5 * (i + 1))
        except requests.RequestException:
            time.sleep(2)
    return None

# ---------------------------------------------------------------- App Store
def appstore(name, term, sellerrx):
    r = get("https://itunes.apple.com/search", params={"term": term, "country": "nl", "entity": "software", "limit": 8})
    if not r:
        return {"error": "zoeken mislukt"}
    hit = None
    for x in r.json().get("results", []):
        if re.search(sellerrx, (x.get("sellerName", "") + " " + x.get("trackName", "")), re.I):
            hit = x
            break
    if not hit:
        return {"error": f"geen app gevonden voor '{term}'"}
    out = {"app": hit["trackName"], "seller": hit.get("sellerName"), "id": hit["trackId"],
           "url": hit.get("trackViewUrl"), "rating_all": hit.get("averageUserRating"),
           "count_all": hit.get("userRatingCount"), "rating_current_version": hit.get("averageUserRatingForCurrentVersion"),
           "count_current_version": hit.get("userRatingCountForCurrentVersion"), "version_date": hit.get("currentVersionReleaseDate")}
    revs = []
    for page in range(1, 11):
        rr = get(f"https://itunes.apple.com/nl/rss/customerreviews/page={page}/id={hit['trackId']}/sortby=mostrecent/json")
        if not rr:
            break
        try:
            ent = rr.json()["feed"].get("entry", [])
        except Exception:
            break
        if isinstance(ent, dict):
            ent = [ent]
        for e in ent:
            if "im:rating" not in e:
                continue
            revs.append({"r": int(e["im:rating"]["label"]), "d": e["updated"]["label"][:10],
                         "t": (e.get("content", {}).get("label") or "").strip(),
                         "a": e.get("author", {}).get("name", {}).get("label")})
        time.sleep(0.6)
    if not revs:
        out["recent"] = None
        return out
    def stats(sub):
        if not sub:
            return None
        c = collections.Counter(x["r"] for x in sub)
        return {"n": len(sub), "mean": round(sum(x["r"] for x in sub) / len(sub), 2),
                "pct5": round(100 * c[5] / len(sub)), "pct1": round(100 * c[1] / len(sub))}
    def within(days):
        lim = (NOW - timedelta(days=days)).strftime("%Y-%m-%d")
        return [x for x in revs if x["d"] >= lim]
    days = collections.Counter(x["d"] for x in revs)
    texts = [re.sub(r"\W+", " ", x["t"].lower()).strip() for x in revs if x["t"]]
    out["recent"] = {"sample_n": len(revs), "from": min(x["d"] for x in revs), "to": max(x["d"] for x in revs),
                     "all_sample": stats(revs), "last_90d": stats(within(90)), "last_365d": stats(within(365)),
                     "max_reviews_one_day": max(days.values()), "unique_text_ratio": round(len(set(texts)) / len(texts), 2) if texts else None,
                     "short_5star_share": round(100 * sum(1 for x in revs if x["r"] == 5 and len(x["t"]) < 25) / max(1, sum(1 for x in revs if x["r"] == 5)))}
    return out

# ---------------------------------------------------------------- Nieuws
def news(name, extra):
    q_base = f'"{extra or name}"'
    queries = [f"{q_base} boete OR sanctie", f"{q_base} datalek OR hack OR cyberaanval", f"{q_base} rechtbank OR massaclaim OR rechter",
               f"{q_base} ACM OR toezichthouder OR onderzoek", f"{q_base} storing", f"{q_base} Consumentenbond OR Kassa OR Radar",
               f"{q_base} klachten OR misleiding OR fraude", f"{q_base} beste OR winnaar OR tevredenheid"]
    seen, items = set(), []
    for q in queries:
        r = get("https://news.google.com/rss/search", params={"q": q + " when:5y", "hl": "nl", "gl": "NL", "ceid": "NL:nl"})
        time.sleep(0.8)
        if not r:
            continue
        for m in re.finditer(r"<item>(.*?)</item>", r.text, re.S):
            blk = m.group(1)
            t = re.search(r"<title>(.*?)</title>", blk, re.S)
            l = re.search(r"<link>(.*?)</link>", blk, re.S)
            p = re.search(r"<pubDate>(.*?)</pubDate>", blk, re.S)
            s = re.search(r"<source[^>]*>(.*?)</source>", blk, re.S)
            if not (t and p):
                continue
            title = re.sub(r"&amp;", "&", re.sub(r"<!\[CDATA\[|\]\]>", "", t.group(1))).strip()
            key = re.sub(r"\W+", "", title.lower())[:60]
            if key in seen or name.lower().split(".")[0].split()[0] not in title.lower():
                continue
            seen.add(key)
            try:
                dt = datetime.strptime(p.group(1)[:25], "%a, %d %b %Y %H:%M:%S")
            except Exception:
                continue
            cats = [(c, sev) for c, rx, sev in CATS if re.search(rx, title, re.I)]
            items.append({"date": dt.strftime("%Y-%m-%d"), "title": title, "source": (s.group(1) if s else None),
                          "url": l.group(1).strip() if l else None, "cats": [c for c, _ in cats],
                          "suggested_sev": min([s_ for _, s_ in cats], default=0)})
    items.sort(key=lambda x: x["date"], reverse=True)
    by_month = collections.Counter(i["date"][:7] for i in items if i["suggested_sev"] < 0)
    last12 = [i for i in items if i["date"] >= (NOW - timedelta(days=365)).strftime("%Y-%m-%d")]
    prev12 = [i for i in items if (NOW - timedelta(days=730)).strftime("%Y-%m-%d") <= i["date"] < (NOW - timedelta(days=365)).strftime("%Y-%m-%d")]
    neg = lambda L: sum(1 for i in L if i["suggested_sev"] < 0)
    return {"n_items": len(items), "negative_last_12m": neg(last12), "negative_prev_12m": neg(prev12),
            "total_last_12m": len(last12), "total_prev_12m": len(prev12), "items": items[:60]}

# ---------------------------------------------------------------- Rechtspraak
def courts(name, extra):
    out = {}
    for label, params in (("alle_jaren", {}), ("laatste_5_jaar", {"date": ["2021-12-15", "2026-12-15"]})):
        p = {"q": f'"{extra or name}"', "max": 5, "return": "DOC"}
        p.update(params)
        r = get("https://data.rechtspraak.nl/uitspraken/zoeken", params=p)
        time.sleep(0.8)
        if not r:
            out[label] = None
            continue
        m = re.search(r"Aantal gevonden ECLI.s: (\d+)", r.text)
        out[label] = int(m.group(1)) if m else None
    out["opmerking"] = "Aantal uitspraken waarin de naam voorkomt (ook als eiser of als partij in een andere zaak); geen oordeel over het bedrijf."
    return out

def collect(slug):
    name, term, rx, extra = COMPANIES[slug]
    d = {"slug": slug, "company": name, "collected_on": NOW.strftime("%Y-%m-%d"), "adapter_version": "0.2"}
    d["appstore"] = appstore(name, term, rx)
    d["news"] = news(name, extra)
    d["courts"] = None  # rechtspraak-adapter uitgeschakeld: de q-parameter filtert niet betrouwbaar (zie PLAN.md)
    json.dump(d, open(os.path.join(AUTO, slug + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    a = d["appstore"]
    print(f"{slug:14} app={a.get('app')!s:28.28} {a.get('rating_all')} recent90={((a.get('recent') or {}).get('last_90d') or {}).get('mean')} "
          f"nieuws={d['news']['n_items']} neg12m={d['news']['negative_last_12m']}")

if __name__ == "__main__":
    for s in (sys.argv[1:] or list(COMPANIES)):
        collect(s)
