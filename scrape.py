"""Discover paid Android games (US store) and fetch details. Resumable.
Usage: python scrape.py [max_queries]
"""
import json, os, sys, time, random
from google_play_scraper import search, app

COUNTRY, LANG = "us", "en"
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data"); os.makedirs(DATA, exist_ok=True)
IDS_FILE = os.path.join(DATA, "ids.json")        # appId -> search-result summary
DETAIL_FILE = os.path.join(DATA, "details.jsonl")  # one detail record per line
DONE_Q_FILE = os.path.join(DATA, "done_queries.json")

TERMS = ["paid", "premium", "no ads", "no in-app purchases", "offline", "pay once", "one time purchase",
         "indie", "pixel", "roguelike", "roguelite", "survival", "horror", "survival horror", "zombie",
         "shooter", "fps", "platformer", "metroidvania", "souls-like", "hack and slash", "beat em up",
         "fighting", "stealth", "sandbox", "open world", "crafting", "base building", "tower defense",
         "rpg", "action rpg", "adventure", "puzzle action", "co-op", "multiplayer", "sci-fi", "post apocalyptic",
         "simulator", "simulation", "management", "city builder", "farming", "driving", "racing", "flight simulator",
         "military", "war", "tactical", "strategy action", "bullet hell", "arcade", "retro", "story driven",
         "console quality", "ported from PC", "pc port", "steam game", "dungeon crawler", "monster", "boss fight",
         "stealth action", "cyberpunk", "medieval", "fantasy action", "ninja", "samurai", "vampire", "lab", "virus",
         "outbreak", "pandemic", "plague", "epidemic"]
TERMS += ["top down shooter", "twin stick shooter", "isometric action", "action adventure", "psychological horror",
          "creepy", "escape room horror", "stealth horror", "alien", "mutant", "bioweapon", "infection", "parasite",
          "science lab escape", "outbreak survival", "apocalypse survival", "wasteland", "space survival",
          "underwater survival", "island survival", "colony sim", "factory builder", "automation", "tycoon",
          "life simulator", "job simulator", "truck simulator", "building simulator", "prison", "detective",
          "noir", "mystery", "2d action", "3d action", "hardcore", "challenging", "difficult", "action platformer",
          "parkour", "sword", "gun", "sniper", "heist", "spy", "mech", "robot", "kaiju", "dinosaur", "pirate",
          "viking", "knight", "wizard", "dark fantasy", "gothic", "lovecraft", "cult", "demon", "ghost",
          "console port", "AAA mobile", "full game", "complete edition", "definitive edition", "enhanced edition",
          "GOG", "controller support", "gamepad", "indie darling", "award winning", "no microtransactions",
          "no wifi needed", "buy once play forever", "premium pixel", "premium action", "premium simulation",
          "premium survival", "premium horror", "premium shooter", "premium adventure", "premium roguelike"]
TERMS += ["deckbuilder", "deck building roguelike", "card roguelike", "roguelike deckbuilder", "card battler", "auto battler",
          "claw machine", "pinball roguelike", "idle roguelike", "turn based roguelike", "tactical roguelike", "dungeon roguelike",
          "puzzle roguelike", "arcade roguelike", "physics game", "clicker premium", "merge game premium", "cozy game",
          "cozy premium", "relaxing premium", "narrative adventure", "visual novel", "point and click", "walking simulator",
          "exploration game", "metroidvania premium", "boss rush", "arena survivors", "survivors like", "vampire survivors",
          "horde survival", "wave survival", "extraction shooter", "looter shooter", "dungeon crawler premium", "grid dungeon",
          "turn based tactics", "xcom like", "fire emblem like", "tower defense roguelike", "autobattler roguelike", "gacha free premium",
          "Stray Fawn", "Devolver", "Team17", "Chucklefish", "Humble Games", "Netflix games", "Square Enix premium", "Capcom premium",
          "Playdigious", "Dotemu", "Raw Fury", "Annapurna", "Hypergryph", "tinyBuild", "Noodlecake", "Kongregate premium"]
SUFFIXES = ["", " game", " premium game", " offline game", " paid"]


def load(path, default):
    return json.load(open(path)) if os.path.exists(path) else default


def discover(max_queries):
    ids = load(IDS_FILE, {})
    done = set(load(DONE_Q_FILE, []))
    queries = [t + s for t in TERMS for s in SUFFIXES]
    random.Random(1).shuffle(queries)
    n = 0
    for q in queries:
        if q in done:
            continue
        if n >= max_queries:
            break
        try:
            res = search(q, lang=LANG, country=COUNTRY, n_hits=30)
        except Exception as e:
            print("search fail", q, e); time.sleep(5); continue
        new = 0
        for r in res:
            if r["appId"] not in ids:
                ids[r["appId"]] = r; new += 1
        done.add(q); n += 1
        print(f"[{n}] {q!r}: {len(res)} hits, {new} new, total {len(ids)}")
        json.dump(ids, open(IDS_FILE, "w")); json.dump(sorted(done), open(DONE_Q_FILE, "w"))
        time.sleep(random.uniform(1.0, 2.0))
    return ids


def fetch_details(ids):
    have = set()
    if os.path.exists(DETAIL_FILE):
        for line in open(DETAIL_FILE, encoding="utf-8"):
            have.add(json.loads(line)["appId"])
    # keep only candidates: not marked free by search (or unknown)
    todo = [i for i, r in ids.items() if i not in have and r.get("free") is not True]
    print(f"{len(todo)} candidates to fetch details for")
    with open(DETAIL_FILE, "a", encoding="utf-8") as f:
        for k, i in enumerate(todo, 1):
            try:
                d = app(i, lang=LANG, country=COUNTRY)
            except Exception as e:
                print("detail fail", i, e); time.sleep(3); continue
            keep = {x: d.get(x) for x in ["appId", "title", "developer", "genre", "genreId", "free", "price", "currency",
                    "minInstalls", "realInstalls", "score", "ratings", "reviews", "released", "updated",
                    "offersIAP", "containsAds", "size", "contentRating", "url"]}
            f.write(json.dumps(keep, default=str) + "\n"); f.flush()
            if k % 25 == 0:
                print(f"details {k}/{len(todo)}")
            time.sleep(random.uniform(0.7, 1.5))


if __name__ == "__main__":
    mq = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    fetch_details(discover(mq))

