"""Rooktest van de applicatie: alle hoofdroutes moeten antwoorden. Draai: python -m app.test_app (tijdelijke database)."""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fastapi.testclient import TestClient
from app import db
db.DB = os.path.join(tempfile.mkdtemp(), "test.db")     # nooit de echte database gebruiken
if not os.path.exists(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "_scores.json")):
    from scripts import setup_demo            # schone checkout: eerst de fictieve demo opbouwen
    setup_demo.main()
from app.main import app

def main():
    c = TestClient(app)
    lst = c.get("/api/bedrijven").json()
    assert len(lst) >= 2, "minimaal twee bedrijven met score nodig (draai scripts/setup_demo.py)"
    a, b, sec = lst[0]["slug"], lst[1]["slug"], lst[0]["sector"]
    reg = [r for r in c.get("/api/register").json() if r.get("report")]
    ok = ["/", "/?q=a", f"/?sector={sec}&sort=verschil", f"/bedrijf/{a}", f"/sector/{sec}", f"/vergelijk?s={a}&s={b}", "/register", "/methode", "/methode/audit",
          "/methode/vervolg", f"/bedrijf/{a}/melding", "/api/bedrijven", f"/api/bedrijven/{a}", "/api/register", "/health", "/admin", "/admin/bedrijven",
          "/admin/meldingen", "/admin/audits", "/admin/log"]
    if reg:
        ok += [f"/register/{reg[0]['slug']}", f"/admin/audits/{reg[0]['slug']}"]
    for u in ok:
        r = c.get(u)
        assert r.status_code == 200, (u, r.status_code)
    assert "Zwaarste gebeurtenis" in c.get(f"/vergelijk?s={a}&s={b}").text   # vergelijking toont echt een tabel
    for u in ["/bedrijf/bestaatniet", "/register/nietbestaand", "/admin/audits/x..y", "/bedrijf/..%2f..%2fetc"]:
        assert c.get(u).status_code == 404, u
    r = c.post(f"/bedrijf/{a}/melding", data={"kind": "fout", "body": "te kort"})
    assert "minimaal 15" in r.text
    r = c.post(f"/bedrijf/{a}/melding", data={"kind": "fout", "body": "Een voldoende uitgebreide melding met bron."})
    assert "kenmerk" in r.text and len(db.meldingen()) == 1
    assert c.post("/admin/herbereken", follow_redirects=False).status_code == 303
    # HTML-injectie wordt ge-escaped
    c.post(f"/bedrijf/{a}/melding", data={"kind": "weerwoord", "name": "<script>x</script>", "body": "<b>reactie</b> met voldoende tekst erin"})
    m = [x for x in db.meldingen() if x["kind"] == "weerwoord"][0]
    c.post(f"/admin/meldingen/{m['id']}", data={"status": "afgehandeld", "published": "1"})
    page = c.get(f"/bedrijf/{a}").text
    assert "<script>x</script>" not in page and "&lt;b&gt;reactie" in page
    print("ok", len(ok), "routes en formulieren")

if __name__ == "__main__":
    main()
