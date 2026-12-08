# Google Play premium games (US, USD)

Paid Android games scraped from the US Google Play store, for pricing research: price vs ratings, installs and age.

## Install on a Raspberry Pi

```bash
git clone <your-repo-url> playstore-premium-games
cd playstore-premium-games
python3 build_db.py                # builds data/games.db (standard library only)
sqlite3 data/games.db "SELECT * FROM price_tiers;"
```

`data/games.db` is also committed, so you can skip the build step and just point your data tool at it.

### Table `games`
`app_id, title, developer, genre, genre_id, price_usd, min_installs, real_installs, score, ratings, reviews, released, offers_iap, contains_ads, size, content_rating, url, rev_proxy, scraped_at`

- `min_installs` is Google's install bucket floor (1K+, 10K+, ...). `real_installs` is a finer estimate and not always accurate.
- `rev_proxy = ratings * price_usd`, a relative revenue proxy only (ratings are roughly 1-3% of buyers).
- View `price_tiers` summarises by price band.

Example (closest comparables to a $9.99 action game):

```sql
SELECT title, price_usd, ratings, score, released FROM games
WHERE genre_id IN ('GAME_ACTION','GAME_SIMULATION') AND price_usd BETWEEN 7 AND 10 AND ratings >= 100
ORDER BY ratings DESC;
```

## Refresh the data (optional, needs `pip install -r requirements.txt`)

```bash
python3 scrape.py 700        # resumable; discovers paid games, then fetches details (slow, throttled)
python3 build_db.py          # rebuild games.db
python3 build_browser.py     # rebuild data/games.html, a standalone browsable table
python3 analyze.py           # price-tier summary, CSV and chart (needs pandas + matplotlib)
```

Notes
- `scrape.py` is throttled on purpose. Scraping Google Play is against Google's terms, so keep it small and personal and keep this repo private.
- `data/ids.json` (search cache, ~29 MB) is not committed. It is rebuilt by `scrape.py`.
- Prices are USD from the `us` store only. The dataset is a sample found through keyword searches, not every paid game.
