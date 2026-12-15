"""SQLite voor meldingen, reacties van bedrijven en het beheerlogboek (lokaal, data/app.db)."""
import os, sqlite3, time
from datetime import datetime

DB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "app.db")

KINDS = {"fout": "Fout of aanvulling melden", "correctie": "Feitelijke correctie (bedrijf)", "weerwoord": "Reactie van het bedrijf (recht van weerwoord)",
         "bezwaar": "Bezwaar tegen een oordeel"}
STATUSES = ["open", "in behandeling", "afgehandeld", "afgewezen"]

def conn():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    c.execute("""CREATE TABLE IF NOT EXISTS meldingen(
        id INTEGER PRIMARY KEY AUTOINCREMENT, created TEXT, slug TEXT, kind TEXT, name TEXT, contact TEXT, body TEXT,
        status TEXT DEFAULT 'open', note TEXT DEFAULT '', published INTEGER DEFAULT 0, handled TEXT)""")
    c.execute("CREATE TABLE IF NOT EXISTS log(id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, action TEXT, detail TEXT)")
    return c

def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M")

def add_melding(slug, kind, name, contact, body):
    with conn() as c:
        cur = c.execute("INSERT INTO meldingen(created,slug,kind,name,contact,body) VALUES(?,?,?,?,?,?)", (now(), slug, kind, name[:120], contact[:200], body[:3000]))
        return cur.lastrowid

def meldingen(status=None, slug=None, published=None):
    q, a = "SELECT * FROM meldingen WHERE 1=1", []
    if status:
        q += " AND status=?"; a.append(status)
    if slug:
        q += " AND slug=?"; a.append(slug)
    if published is not None:
        q += " AND published=?"; a.append(int(published))
    with conn() as c:
        return [dict(r) for r in c.execute(q + " ORDER BY id DESC", a)]

def update_melding(mid, status, note, published):
    with conn() as c:
        c.execute("UPDATE meldingen SET status=?, note=?, published=?, handled=? WHERE id=?", (status, note[:2000], int(published), now(), mid))

def log(action, detail=""):
    with conn() as c:
        c.execute("INSERT INTO log(ts,action,detail) VALUES(?,?,?)", (now(), action, detail[:500]))

def get_log(n=80):
    with conn() as c:
        return [dict(r) for r in c.execute("SELECT * FROM log ORDER BY id DESC LIMIT ?", (n,))]

def counts():
    with conn() as c:
        r = c.execute("SELECT status, COUNT(*) n FROM meldingen GROUP BY status").fetchall()
    return {x["status"]: x["n"] for x in r}
