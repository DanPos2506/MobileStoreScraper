"""Builds data/games.db (SQLite) from data/details.jsonl. Pure standard library, runs on a Raspberry Pi."""
import json, os, sqlite3
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "data", "details.jsonl")
DB = os.path.join(HERE, "data", "games.db")

SCHEMA = """
CREATE TABLE games (
  app_id TEXT PRIMARY KEY, title TEXT, developer TEXT, genre TEXT, genre_id TEXT,
  price_usd REAL, min_installs INTEGER, real_installs INTEGER, score REAL, ratings INTEGER,
  reviews INTEGER, released TEXT, offers_iap INTEGER, contains_ads INTEGER, size TEXT,
  content_rating TEXT, url TEXT, rev_proxy REAL, scraped_at TEXT
);
CREATE INDEX idx_price ON games(price_usd);
CREATE INDEX idx_genre ON games(genre_id);
CREATE INDEX idx_ratings ON games(ratings);
CREATE VIEW price_tiers AS
SELECT CASE WHEN price_usd<=1 THEN '1) <=1' WHEN price_usd<=2 THEN '2) 1-2' WHEN price_usd<=3 THEN '3) 2-3'
            WHEN price_usd<=5 THEN '4) 3-5' WHEN price_usd<=7 THEN '5) 5-7' WHEN price_usd<=9 THEN '6) 7-9'
            WHEN price_usd<=12 THEN '7) 9-12' ELSE '8) 12+' END AS tier,
       COUNT(*) AS n, AVG(score) AS avg_score, SUM(ratings) AS total_ratings, SUM(rev_proxy) AS total_rev_proxy
FROM games GROUP BY tier ORDER BY tier;
"""

def iso(s):
    try:
        return datetime.strptime(s, "%b %d, %Y").strftime("%Y-%m-%d")
    except Exception:
        return None

if os.path.exists(DB):
    os.remove(DB)
con = sqlite3.connect(DB)
con.executescript(SCHEMA)
now = datetime.now().strftime("%Y-%m-%d")
seen, n = set(), 0
for line in open(SRC, encoding="utf-8"):
    try:
        d = json.loads(line)
    except Exception:
        continue
    if d["appId"] in seen or d.get("free") or not d.get("price") or d.get("currency") != "USD":
        continue
    seen.add(d["appId"])
    ratings = d.get("ratings") or 0
    con.execute("INSERT INTO games VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
        d["appId"], d["title"], d.get("developer"), d.get("genre"), d.get("genreId"), d["price"],
        d.get("minInstalls"), d.get("realInstalls"), d.get("score"), ratings, d.get("reviews"),
        iso(d.get("released") or ""), int(bool(d.get("offersIAP"))), int(bool(d.get("containsAds"))),
        d.get("size"), d.get("contentRating"), d.get("url"), ratings * d["price"], now))
    n += 1
con.commit(); con.close()
print(f"{n} paid games -> {DB}")
