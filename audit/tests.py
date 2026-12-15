"""Gegevenstests voor een Open Dossier-audit.

Invoer (CSV, UTF-8, kolomnamen zoals hieronder). Klantgegevens zijn gehasht of geanonimiseerd aangeleverd;
dit script bewaart niets en schrijft alleen aggregaten.

orders.csv           order_id,date,value,returned,complaint,delivered_late
invites.csv          order_id,invite_date
reviews.csv          review_id,date,rating,text,reviewer_id,order_id
removals.csv         review_id,date,rating,reason
platform_export.csv  review_id
"""
import csv, os, re, collections
from datetime import date, timedelta
from .stats import two_prop_z, wilson, median, mad

def rows(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

def fp(p):
    return "<0,001" if p < 0.001 else f"{p:.3f}".replace(".", ",")

def flag(x):
    return str(x).strip().lower() in ("1", "true", "ja", "yes")

def d(s):
    return date.fromisoformat(str(s)[:10])

# --------------------------------------------------------------------------- A1
def invitation_coverage(orders, invites):
    ids = {r["order_id"] for r in invites}
    elig = [o for o in orders if not flag(o.get("cancelled", 0))]
    inv = sum(1 for o in elig if o["order_id"] in ids)
    n = len(elig)
    cov = inv / n if n else 0.0
    by_month = collections.defaultdict(lambda: [0, 0])
    for o in elig:
        m = o["date"][:7]
        by_month[m][1] += 1
        by_month[m][0] += o["order_id"] in ids
    lo, hi = wilson(inv, n)
    level = "aangetoond" if cov >= 0.90 else "gedeeltelijk" if cov >= 0.75 else "niet aangetoond"
    return dict(criterion="A1", orders=n, invited=inv, coverage=round(cov, 4), ci95=[round(lo, 4), round(hi, 4)],
                by_month={m: round(v[0] / v[1], 3) for m, v in sorted(by_month.items())}, norm=0.90,
                suggested_level=level, adverse=False,
                note=f"{inv} van {n} orders uitgenodigd ({cov:.0%}; 95%-interval {lo:.0%} tot {hi:.0%}; norm 90%).")

# --------------------------------------------------------------------------- A2
def selectivity(orders, invites):
    ids = {r["order_id"] for r in invites}
    out, flagged = [], []
    for proxy, label in (("returned", "retour"), ("complaint", "klacht"), ("delivered_late", "vertraging")):
        g1 = [o for o in orders if flag(o.get(proxy, 0))]
        g0 = [o for o in orders if not flag(o.get(proxy, 0))]
        if len(g1) < 30:
            out.append(dict(proxy=label, n_group=len(g1), tested=False))
            continue
        x1 = sum(o["order_id"] in ids for o in g1)
        x0 = sum(o["order_id"] in ids for o in g0)
        z, p = two_prop_z(x1, len(g1), x0, len(g0))
        r1, r0 = x1 / len(g1), x0 / len(g0)
        bad = (r0 - r1) > 0.05 and p < 0.01
        out.append(dict(proxy=label, n_group=len(g1), invite_rate_group=round(r1, 4), invite_rate_other=round(r0, 4),
                        difference_pp=round(100 * (r1 - r0), 1), p_value=p, tested=True, flagged=bad))
        if bad:
            flagged.append(f"{label}: {r1:.0%} uitgenodigd tegenover {r0:.0%} (verschil {100*(r0-r1):.0f} punten, p {"" if p < 0.001 else "= "}{fp(p)})")
    tested = [x for x in out if x.get("tested")]
    if flagged:
        return dict(criterion="A2", proxies=out, suggested_level="niet aangetoond", adverse=True,
                    note="Selectie op tevredenheid aangetroffen: " + "; ".join(flagged) + ".")
    if not tested:
        return dict(criterion="A2", proxies=out, suggested_level="verklaard", adverse=False,
                    note="Te weinig gevallen per groep om te toetsen (minimaal 30 nodig).")
    return dict(criterion="A2", proxies=out, suggested_level="aangetoond", adverse=False,
                note="Geen significant lagere kans op uitnodiging bij retour, klacht of vertraging.")

# --------------------------------------------------------------------------- A4
def purchase_link(reviews, orders):
    omap = {o["order_id"]: o for o in orders}
    n = len(reviews)
    ok = 0
    for r in reviews:
        o = omap.get(r.get("order_id"))
        if o and d(r["date"]) >= d(o["date"]):
            ok += 1
    share = ok / n if n else 0.0
    level = "aangetoond" if share >= 0.95 else "gedeeltelijk" if share >= 0.80 else "niet aangetoond"
    return dict(criterion="A4", reviews=n, linked=ok, share=round(share, 4), suggested_level=level, adverse=False,
                note=f"{ok} van {n} reviews zijn aan een order gekoppeld ({share:.0%}; norm 95%).")

# --------------------------------------------------------------------------- A5
def removal_asymmetry(reviews, removals):
    if removals is None:
        return dict(criterion="A5", suggested_level="verklaard", adverse=False, note="Geen verwijderlog aangeleverd.")
    all_rev = {r["review_id"]: int(r["rating"]) for r in reviews}
    for r in removals:
        all_rev.setdefault(r["review_id"], int(r["rating"]))
    removed = {r["review_id"] for r in removals}
    neg = [k for k, v in all_rev.items() if v <= 2]
    pos = [k for k, v in all_rev.items() if v >= 4]
    xn, xp = sum(k in removed for k in neg), sum(k in removed for k in pos)
    rn, rp = (xn / len(neg) if neg else 0), (xp / len(pos) if pos else 0)
    z, p = two_prop_z(xn, len(neg), xp, len(pos))
    ratio = rn / rp if rp else (float("inf") if rn else 1.0)
    reasons = collections.Counter(r.get("reason", "onbekend") for r in removals)
    flagged = p < 0.01 and ratio >= 1.5
    adverse = False   # geen knock-outcriterium; een zeer scheve verwijdering (5x of meer) telt wel als niet aangetoond
    level = "aangetoond" if not flagged else "niet aangetoond" if ratio >= 5 else "gedeeltelijk"
    return dict(criterion="A5", removed_negative=xn, negative_total=len(neg), removed_positive=xp, positive_total=len(pos),
                rate_negative=round(rn, 4), rate_positive=round(rp, 4), ratio=None if ratio == float("inf") else round(ratio, 2),
                p_value=p, reasons=dict(reasons), suggested_level=level, adverse=adverse,
                note=f"Verwijderd: {rn:.1%} van de negatieve (1-2 sterren) tegenover {rp:.1%} van de positieve (4-5 sterren) reviews; p {"" if p < 0.001 else "= "}{fp(p)}.")

# --------------------------------------------------------------------------- A6
def publication_consistency(reviews, platform, removals=None):
    if platform is None:
        return dict(criterion="A6", suggested_level="verklaard", adverse=False, note="Geen platformexport aangeleverd.")
    removed = {r["review_id"] for r in (removals or [])}
    mine = {r["review_id"] for r in reviews} - removed   # gepubliceerd volgens eigen administratie
    theirs = {r["review_id"] for r in platform}
    missing, extra = mine - theirs, theirs - mine
    total = len(mine | theirs)
    mism = (len(missing) + len(extra)) / total if total else 0.0
    level = "aangetoond" if mism <= 0.01 else "gedeeltelijk" if mism <= 0.05 else "niet aangetoond"
    return dict(criterion="A6", own_published=len(mine), platform=len(theirs), missing_on_platform=len(missing), unknown_on_platform=len(extra),
                mismatch=round(mism, 4), suggested_level=level, adverse=False,
                note=f"Eigen administratie {len(mine)} gepubliceerde reviews, platform {len(theirs)}; {len(missing)} ontbreken op het platform, {len(extra)} onbekend in de administratie.")

# --------------------------------------------------------------------------- A9
def _shingles(text):
    w = re.sub(r"[^a-z0-9 ]", " ", str(text).lower()).split()
    if len(w) < 6:
        return None
    return {" ".join(w[i:i + 3]) for i in range(len(w) - 2)}

def authenticity(reviews):
    n = len(reviews)
    if n == 0:
        return dict(criterion="A9", suggested_level="niet aangetoond", adverse=False, note="Geen reviews aangeleverd.")
    # bursts
    cnt = collections.Counter(r["date"][:10] for r in reviews)
    five = collections.Counter(r["date"][:10] for r in reviews if int(r["rating"]) == 5)
    days = sorted(cnt)
    lo, hi = d(days[0]), d(days[-1])
    span = [(lo + timedelta(days=i)).isoformat() for i in range((hi - lo).days + 1)]
    series = [cnt.get(x, 0) for x in span]
    med, m = median(series), mad(series)
    sc = 1.4826 * m if m > 0 else max(1.0, med ** 0.5)
    bursts = []
    for x in span:
        z = (cnt.get(x, 0) - med) / sc
        if z > 6 and cnt.get(x, 0) >= 10:
            bursts.append(dict(date=x, reviews=cnt[x], five_star=five.get(x, 0), z=round(z, 1)))
    # duplicaten (inverted index op 3-woord-shingles)
    sh, post = {}, collections.defaultdict(list)
    for i, r in enumerate(reviews):
        s = _shingles(r.get("text", ""))
        if s:
            sh[i] = s
            for g in s:
                post[g].append(i)
    pairs, seen = 0, set()
    for i, s in sh.items():
        cand = collections.Counter(j for g in s for j in post[g] if j > i)
        for j, shared in cand.items():
            if shared >= 3 and (i, j) not in seen:
                u = len(s | sh[j])
                if u and shared / u >= 0.8:
                    pairs += 1
                    seen.add((i, j))
    dup_reviews = len({i for p in seen for i in p})
    dup_share = dup_reviews / len(sh) if sh else 0.0
    # reviewergeschiedenis
    by_rev = collections.defaultdict(list)
    for r in reviews:
        by_rev[r.get("reviewer_id")].append(int(r["rating"]))
    multi = {k: v for k, v in by_rev.items() if len(v) >= 3}
    allfive = [k for k, v in multi.items() if all(x == 5 for x in v)]
    allfive_share = len(allfive) / len(multi) if multi else 0.0
    flags = []
    if bursts:
        flags.append(f"{len(bursts)} dag(en) met een piek (bijvoorbeeld {bursts[0]['date']}: {bursts[0]['reviews']} reviews, {bursts[0]['five_star']} met 5 sterren)")
    if dup_share > 0.03:
        flags.append(f"{dup_share:.0%} van de reviewteksten is (bijna) gelijk aan een andere review")
    if allfive_share > 0.5 and len(multi) >= 5:
        flags.append(f"{allfive_share:.0%} van de terugkerende reviewers laat uitsluitend 5 sterren achter")
    heavy = (sum(b["reviews"] for b in bursts) / n > 0.05) or dup_share > 0.10
    level = "aangetoond" if not flags else ("niet aangetoond" if heavy else "gedeeltelijk")
    return dict(criterion="A9", reviews=n, bursts=bursts, duplicate_pairs=pairs, duplicate_share=round(dup_share, 4),
                recurring_reviewers=len(multi), recurring_all_five_star=len(allfive),
                suggested_level=level, adverse=bool(flags) and heavy,
                note=("Geen afwijkingen in patroonanalyse; interviews en directieverklaring blijven nodig. " if not flags else "Afwijkingen: " + "; ".join(flags) + ". Bespreek met het bedrijf vóór conclusie."))

# --------------------------------------------------------------------------- alles
def _nl(res):
    for t in res.values():
        if "note" in t:
            t["note"] = re.sub(r"(\d)\.(\d)", r"\1,\2", t["note"])
    return res

def run_all(folder):
    orders = rows(os.path.join(folder, "orders.csv"))
    invites = rows(os.path.join(folder, "invites.csv"))
    reviews = rows(os.path.join(folder, "reviews.csv"))
    removals = rows(os.path.join(folder, "removals.csv"))
    platform = rows(os.path.join(folder, "platform_export.csv"))
    res = {}
    if orders and invites is not None:
        res["A1"] = invitation_coverage(orders, invites)
        res["A2"] = selectivity(orders, invites)
    if reviews and orders:
        res["A4"] = purchase_link(reviews, orders)
    if reviews:
        res["A5"] = removal_asymmetry(reviews, removals)
        res["A6"] = publication_consistency(reviews, platform, removals)
        res["A9"] = authenticity(reviews)
    return _nl(res)
