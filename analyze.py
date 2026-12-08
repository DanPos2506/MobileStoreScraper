import json, os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
rows = [json.loads(l) for l in open(os.path.join(HERE, "data", "details.jsonl"), encoding="utf-8")]
df = pd.DataFrame(rows).drop_duplicates("appId")
df = df[(df.free == False) & (df.currency == "USD") & (df.price > 0)]
df = df[df.genreId.isin(["GAME_ACTION", "GAME_SIMULATION", "GAME_ADVENTURE", "GAME_ARCADE", "GAME_ROLE_PLAYING"])]
df["released"] = pd.to_datetime(df.released, errors="coerce", format="mixed")
df["age_yrs"] = (pd.Timestamp.today() - df.released).dt.days / 365
df["ratings"] = df.ratings.fillna(0)
df["rev_proxy"] = df.ratings * df.price            # relative revenue proxy (ratings ~ 1-3% of buyers)
df["inst_rev"] = df.minInstalls * df.price          # install-bucket-floor revenue (lower bound)
df.to_csv(os.path.join(HERE, "data", "paid_games.csv"), index=False)

bins = [0, 1, 2, 3, 5, 7, 9, 12, 100]
labels = ["<=1", "1-2", "2-3", "3-5", "5-7", "7-9", "9-12", "12+"]
df["tier"] = pd.cut(df.price, bins=bins, labels=labels, right=True)

def summarize(d, name):
    g = d.groupby("tier", observed=True).agg(
        n=("appId", "count"), median_ratings=("ratings", "median"), mean_ratings=("ratings", "mean"),
        median_installs=("minInstalls", "median"), median_score=("score", "median"),
        median_rev_proxy=("rev_proxy", "median"), total_rev_proxy=("rev_proxy", "sum")).round(1)
    print(f"\n=== {name} (n={len(d)}) ===\n{g.to_string()}")
    return g

summarize(df, "All paid action/sim/adventure/arcade/RPG games, US")
summarize(df[df.genreId.isin(["GAME_ACTION", "GAME_SIMULATION"])], "Action + Simulation only")
sub = df[(df.price >= 7) & (df.ratings >= 100)]
print("\n=== Games priced $7+ with 100+ ratings (closest comparables to $9.99) ===")
print(sub.sort_values("ratings", ascending=False)[["title", "price", "genreId", "minInstalls", "ratings", "score", "age_yrs"]].head(40).round(2).to_string(index=False))

fig, ax = plt.subplots(1, 2, figsize=(13, 5))
ax[0].scatter(df.price, df.ratings.clip(lower=1), alpha=.5); ax[0].set_yscale("log")
ax[0].set_xlabel("USD price"); ax[0].set_ylabel("rating count (log) ~ sales"); ax[0].set_title("Price vs rating count")
m = df.groupby("tier", observed=True).ratings.median()
ax[1].bar(m.index.astype(str), m.values); ax[1].set_title("Median rating count by price tier"); ax[1].set_xlabel("USD price tier")
plt.tight_layout(); plt.savefig(os.path.join(HERE, "data", "price_vs_ratings.png"), dpi=120)

