"""Preprocess FronkonGames Steam Games parquet into reproducible CSV and JSON aggregates."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_PATH = ROOT / "data_raw" / "steam_games.parquet"
OUT_DIR = ROOT / "data"
OUT_DIR.mkdir(parents=True, exist_ok=True)

TARGET_GENRES = [
    "Indie",
    "Action",
    "Adventure",
    "Casual",
    "Simulation",
    "Strategy",
    "RPG",
]

START_YEAR = 2006
END_YEAR = 2025
PRICE_OUTLIER_CAP = 100.0


def normalize_genres(val) -> list[str]:
    if val is None:
        return []
    if isinstance(val, (list, tuple, np.ndarray)):
        return [str(x).strip() for x in val if str(x).strip()]
    return []


def compute_fit_metrics(x: np.ndarray, y: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    resid = y - y_pred
    ss_res = float(np.sum(resid ** 2))
    ss_tot = float(np.sum((y - np.mean(y)) ** 2))
    r2 = 1.0 - (ss_res / ss_tot) if ss_tot > 0 else 0.0
    rmse = float(np.sqrt(np.mean(resid ** 2)))
    mae = float(np.mean(np.abs(resid)))
    return {"r2": round(r2, 4), "rmse": round(rmse, 2), "mae": round(mae, 2)}


def main() -> None:
    raw = pd.read_parquet(RAW_PATH)
    raw_count = int(len(raw))
    unique_app_ids = int(raw["appID"].nunique())

    df = raw.drop_duplicates(subset=["appID"]).copy()
    df["dt"] = pd.to_datetime(df["release_date"], format="mixed", errors="coerce")
    bad_dates = int(df["dt"].isna().sum())
    df = df[df["dt"].notna()].copy()

    raw_min_date = df["dt"].min().strftime("%Y-%m-%d")
    raw_max_date = df["dt"].max().strftime("%Y-%m-%d")

    is_playtest = df["name"].str.contains("Playtest", case=False, na=False)
    playtest_count = int(is_playtest.sum())
    playtest_with_price = int((is_playtest & (df["price"] > 0)).sum())
    playtest_with_reviews = int((is_playtest & ((df["positive"] + df["negative"]) > 0)).sum())
    df_no_pt = df[~is_playtest].copy()

    pre_window_count = int((df_no_pt["dt"].dt.year < START_YEAR).sum())
    post_window_count = int((df_no_pt["dt"].dt.year > END_YEAR).sum())

    clean = df_no_pt[(df_no_pt["dt"].dt.year >= START_YEAR) & (df_no_pt["dt"].dt.year <= END_YEAR)].copy()
    clean_count = int(len(clean))

    clean["year"] = clean["dt"].dt.year
    clean["month"] = clean["dt"].dt.month
    clean["quarter"] = clean["dt"].dt.quarter
    clean["ym"] = clean["dt"].dt.strftime("%Y-%m")
    clean["yq"] = clean["year"].astype(str) + "-Q" + clean["quarter"].astype(str)
    clean["dow"] = clean["dt"].dt.dayofweek
    clean["genre_list"] = clean["genres"].apply(normalize_genres)
    clean["total_reviews"] = (clean["positive"].fillna(0) + clean["negative"].fillna(0)).astype(int)
    clean["pos_ratio"] = np.where(
        clean["total_reviews"] > 0,
        clean["positive"].fillna(0) / clean["total_reviews"],
        np.nan,
    )
    clean["price"] = pd.to_numeric(clean["price"], errors="coerce").fillna(0.0)
    clean["price_tier"] = np.select(
        [
            clean["price"] <= 0,
            clean["price"] < 10,
            clean["price"] <= 30,
        ],
        [
            "free",
            "budget",
            "mid",
        ],
        default="premium",
    )

    outlier_price_count = int((clean["price"] > PRICE_OUTLIER_CAP).sum())
    clean["price_capped"] = np.where(clean["price"] <= PRICE_OUTLIER_CAP, clean["price"], np.nan)

    for g in TARGET_GENRES:
        col = f"g_{g.lower()}"
        clean[col] = clean["genre_list"].apply(lambda lst, target=g: target in lst)

    all_months = pd.period_range(f"{START_YEAR}-01", f"{END_YEAR}-12", freq="M")
    month_keys = [str(p) for p in all_months]

    monthly_rows = []
    cum_total = 0
    for ym in month_keys:
        sub = clean[clean["ym"] == ym]
        y, m = map(int, ym.split("-"))
        cnt = int(len(sub))
        cum_total += cnt

        rev_sub = sub[sub["total_reviews"] >= 10]
        paid_sub = sub[(sub["price"] > 0) & (sub["price"] <= PRICE_OUTLIER_CAP)]
        all_valid_price = sub[sub["price"] <= PRICE_OUTLIER_CAP]

        row = {
            "ym": ym,
            "year": y,
            "month": m,
            "releases": cnt,
            "cumulative": cum_total,
            "free": int((sub["price_tier"] == "free").sum()),
            "budget": int((sub["price_tier"] == "budget").sum()),
            "mid": int((sub["price_tier"] == "mid").sum()),
            "premium": int((sub["price_tier"] == "premium").sum()),
            "win": int(sub["windows"].sum()),
            "mac": int(sub["mac"].sum()),
            "linux": int(sub["linux"].sum()),
            "median_paid_price": round(float(paid_sub["price"].median()), 2) if len(paid_sub) else 0.0,
            "mean_paid_price": round(float(paid_sub["price"].mean()), 2) if len(paid_sub) else 0.0,
            "mean_price_all": round(float(all_valid_price["price"].mean()), 2) if len(all_valid_price) else 0.0,
            "avg_pos_ratio": round(float(rev_sub["pos_ratio"].mean() * 100), 2) if len(rev_sub) else None,
            "total_reviews": int(sub["total_reviews"].sum()),
        }
        for g in TARGET_GENRES:
            col = f"g_{g.lower()}"
            row[g] = int(sub[col].sum())
        monthly_rows.append(row)

    monthly_df = pd.DataFrame(monthly_rows)
    monthly_df.to_csv(OUT_DIR / "steam_monthly_releases.csv", index=False)

    # Yearly summary
    yearly_rows = []
    cum_y = 0
    for y in range(START_YEAR, END_YEAR + 1):
        sub = clean[clean["year"] == y]
        cnt = int(len(sub))
        cum_y += cnt
        rev_sub = sub[sub["total_reviews"] >= 10]
        paid_sub = sub[(sub["price"] > 0) & (sub["price"] <= PRICE_OUTLIER_CAP)]
        row = {
            "year": y,
            "releases": cnt,
            "cumulative": cum_y,
            "free": int((sub["price_tier"] == "free").sum()),
            "budget": int((sub["price_tier"] == "budget").sum()),
            "mid": int((sub["price_tier"] == "mid").sum()),
            "premium": int((sub["price_tier"] == "premium").sum()),
            "win": int(sub["windows"].sum()),
            "mac": int(sub["mac"].sum()),
            "linux": int(sub["linux"].sum()),
            "median_paid_price": round(float(paid_sub["price"].median()), 2) if len(paid_sub) else 0.0,
            "mean_paid_price": round(float(paid_sub["price"].mean()), 2) if len(paid_sub) else 0.0,
            "avg_pos_ratio": round(float(rev_sub["pos_ratio"].mean() * 100), 2) if len(rev_sub) else None,
            "reviewed_games": int(len(rev_sub)),
            "total_reviews": int(sub["total_reviews"].sum()),
        }
        for g in TARGET_GENRES:
            g_sub = sub[sub[f"g_{g.lower()}"]]
            g_rev = g_sub[g_sub["total_reviews"] >= 10]
            g_paid = g_sub[(g_sub["price"] > 0) & (g_sub["price"] <= PRICE_OUTLIER_CAP)]
            row[g] = int(len(g_sub))
            row[f"{g}_pct"] = round((len(g_sub) / cnt * 100), 2) if cnt else 0.0
            row[f"{g}_avg_price"] = round(float(g_paid["price"].mean()), 2) if len(g_paid) else 0.0
            row[f"{g}_pos_ratio"] = round(float(g_rev["pos_ratio"].mean() * 100), 2) if len(g_rev) else None
        yearly_rows.append(row)

    yearly_df = pd.DataFrame(yearly_rows)
    yearly_df.to_csv(OUT_DIR / "steam_yearly_summary.csv", index=False)

    # Quarterly summary
    quarterly_rows = []
    cum_q = 0
    for y in range(START_YEAR, END_YEAR + 1):
        for q in range(1, 5):
            yq = f"{y}-Q{q}"
            sub = clean[clean["yq"] == yq]
            cnt = int(len(sub))
            cum_q += cnt
            quarterly_rows.append(
                {
                    "yq": yq,
                    "year": y,
                    "quarter": q,
                    "releases": cnt,
                    "cumulative": cum_q,
                    "free": int((sub["price_tier"] == "free").sum()),
                    "budget": int((sub["price_tier"] == "budget").sum()),
                    "mid": int((sub["price_tier"] == "mid").sum()),
                    "premium": int((sub["price_tier"] == "premium").sum()),
                    "win": int(sub["windows"].sum()),
                    "mac": int(sub["mac"].sum()),
                    "linux": int(sub["linux"].sum()),
                    **{g: int(sub[f"g_{g.lower()}"].sum()) for g in TARGET_GENRES},
                }
            )

    # Daily series (zero-filled for continuous rolling windows)
    full_days = pd.date_range(f"{START_YEAR}-01-01", f"{END_YEAR}-12-31", freq="D")
    daily_counts = clean.groupby("dt").size().reindex(full_days, fill_value=0)
    daily_free = clean[clean["price_tier"] == "free"].groupby("dt").size().reindex(full_days, fill_value=0)
    daily_paid = clean[clean["price_tier"] != "free"].groupby("dt").size().reindex(full_days, fill_value=0)
    daily_indie = clean[clean["g_indie"]].groupby("dt").size().reindex(full_days, fill_value=0)

    daily_df = pd.DataFrame(
        {
            "date": full_days.strftime("%Y-%m-%d"),
            "year": full_days.year,
            "month": full_days.month,
            "dow": full_days.dayofweek,
            "releases": daily_counts.values.astype(int),
            "free": daily_free.values.astype(int),
            "paid": daily_paid.values.astype(int),
            "indie": daily_indie.values.astype(int),
        }
    )
    daily_df.to_csv(OUT_DIR / "steam_daily_releases.csv", index=False)

    # Seasonal / day-of-week matrices
    dow_names = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
    dow_counts = [int((clean["dow"] == i).sum()) for i in range(7)]
    dow_avg_per_day = [round(float(daily_df[daily_df["dow"] == i]["releases"].mean()), 2) for i in range(7)]

    # Month x Day-of-week matrix (average releases per day occurrence)
    month_dow = []
    for m in range(1, 13):
        row_vals = []
        for d in range(7):
            occ = daily_df[(daily_df["month"] == m) & (daily_df["dow"] == d)]
            row_vals.append(round(float(occ["releases"].mean()), 2))
        month_dow.append(row_vals)

    # Genre ranking counter for all genres in cleaned dataset (for Race chart!)
    all_genre_counter = Counter()
    for lst in clean["genre_list"]:
        for g in lst:
            all_genre_counter[g] += 1

    race_genres = [
        "Indie",
        "Action",
        "Adventure",
        "Casual",
        "Simulation",
        "Strategy",
        "RPG",
        "Free To Play",
        "Early Access",
        "Sports",
        "Racing",
        "Massively Multiplayer",
    ]
    race_data = []
    cum_genre = {g: 0 for g in race_genres}
    for y in range(START_YEAR, END_YEAR + 1):
        sub = clean[clean["year"] == y]
        yr_counts = Counter()
        for lst in sub["genre_list"]:
            for g in lst:
                if g in cum_genre:
                    yr_counts[g] += 1
        for g in race_genres:
            cum_genre[g] += yr_counts[g]
        race_data.append(
            {
                "year": y,
                "annual": {g: int(yr_counts[g]) for g in race_genres},
                "cumulative": {g: int(cum_genre[g]) for g in race_genres},
            }
        )

    # Monthly trend fit benchmarks (for summary metadata & notebook parity)
    t = np.arange(len(monthly_df), dtype=float)
    y_vals = monthly_df["releases"].to_numpy(dtype=float)
    p1 = np.poly1d(np.polyfit(t, y_vals, 1))
    p2 = np.poly1d(np.polyfit(t, y_vals, 2))
    p3 = np.poly1d(np.polyfit(t, y_vals, 3))
    exp_coef = np.polyfit(t, np.log1p(y_vals), 1)
    y_exp = np.expm1(exp_coef[0] * t + exp_coef[1])

    fit_summary = {
        "linear": compute_fit_metrics(t, y_vals, p1(t)),
        "poly2": compute_fit_metrics(t, y_vals, p2(t)),
        "poly3": compute_fit_metrics(t, y_vals, p3(t)),
        "exponential": compute_fit_metrics(t, y_vals, y_exp),
    }

    # Monthly peak & milestones
    peak_month_idx = int(monthly_df["releases"].idxmax())
    peak_month = monthly_df.iloc[peak_month_idx]
    peak_year_idx = int(yearly_df["releases"].idxmax())
    peak_year = yearly_df.iloc[peak_year_idx]
    peak_day_idx = int(daily_df["releases"].idxmax())
    peak_day = daily_df.iloc[peak_day_idx]

    # Drilldown games by month (top 8 by total_reviews)
    drilldown = {}
    for ym in month_keys:
        sub = clean[clean["ym"] == ym].nlargest(8, "total_reviews")
        drilldown[ym] = [
            {
                "id": str(r["appID"]),
                "name": str(r["name"]),
                "date": r["dt"].strftime("%Y-%m-%d"),
                "price": round(float(r["price"]), 2),
                "reviews": int(r["total_reviews"]),
                "pos_pct": round(float(r["pos_ratio"] * 100), 1) if pd.notna(r["pos_ratio"]) else None,
                "genres": r["genre_list"][:3],
            }
            for _, r in sub.iterrows()
        ]

    with open(OUT_DIR / "drilldown_games.json", "w", encoding="utf-8") as f:
        json.dump(drilldown, f, ensure_ascii=False, separators=(",", ":"))

    # Notable games explorer (top 180 by total_reviews across 2006-2025)
    notable_df = clean.nlargest(180, "total_reviews")
    notable_games = [
        {
            "id": str(r["appID"]),
            "name": str(r["name"]),
            "year": int(r["year"]),
            "date": r["dt"].strftime("%Y-%m-%d"),
            "price": round(float(r["price"]), 2),
            "reviews": int(r["total_reviews"]),
            "positive": int(r["positive"]),
            "negative": int(r["negative"]),
            "pos_pct": round(float(r["pos_ratio"] * 100), 1) if pd.notna(r["pos_ratio"]) else None,
            "genres": r["genre_list"][:4],
            "mac": bool(r["mac"]),
            "linux": bool(r["linux"]),
        }
        for _, r in notable_df.iterrows()
    ]
    with open(OUT_DIR / "notable_games.json", "w", encoding="utf-8") as f:
        json.dump(notable_games, f, ensure_ascii=False, separators=(",", ":"))

    # Recent daily series (last 5 years? No, compact all 7,305 dates as arrays is tiny ~40KB!)
    summary = {
        "meta": {
            "dataset_name": "Steam Games Dataset (FronkonGames)",
            "kaggle_url": "https://www.kaggle.com/datasets/fronkongames/steam-games-dataset",
            "mirror_url": "https://huggingface.co/datasets/FronkonGames/steam-games-dataset",
            "scraper_repo": "https://github.com/FronkonGames/Steam-Games-Scraper",
            "raw_snapshot_range": [raw_min_date, raw_max_date],
            "window": [START_YEAR, END_YEAR],
            "raw_rows": raw_count,
            "unique_app_ids": unique_app_ids,
            "bad_dates": bad_dates,
            "playtest_removed": playtest_count,
            "playtest_with_price": playtest_with_price,
            "playtest_with_reviews": playtest_with_reviews,
            "pre_2006_excluded": pre_window_count,
            "post_2025_excluded": post_window_count,
            "clean_rows": clean_count,
            "price_outliers_over_100": outlier_price_count,
            "paid_games_clean": int((clean["price"] > 0).sum()),
            "free_games_clean": int((clean["price"] <= 0).sum()),
            "median_paid_price": round(
                float(clean[(clean["price"] > 0) & (clean["price"] <= PRICE_OUTLIER_CAP)]["price"].median()), 2
            ),
            "mean_paid_price": round(
                float(clean[(clean["price"] > 0) & (clean["price"] <= PRICE_OUTLIER_CAP)]["price"].mean()), 2
            ),
            "mac_pct": round(float(clean["mac"].mean() * 100), 1),
            "linux_pct": round(float(clean["linux"].mean() * 100), 1),
            "reviewed_games_clean": int((clean["total_reviews"] > 0).sum()),
            "months_count": len(monthly_df),
            "days_count": len(daily_df),
            "peak_month": {"ym": str(peak_month["ym"]), "releases": int(peak_month["releases"])},
            "peak_year": {"year": int(peak_year["year"]), "releases": int(peak_year["releases"])},
            "peak_day": {"date": str(peak_day["date"]), "releases": int(peak_day["releases"])},
            "fit_monthly_benchmarks": fit_summary,
            "top_genres_total": [
                {"genre": g, "count": int(all_genre_counter[g])} for g in race_genres
            ],
        },
        "genres": TARGET_GENRES,
        "race_genres": race_genres,
        "dow": {
            "labels": dow_names,
            "counts": dow_counts,
            "avg_per_day": dow_avg_per_day,
            "month_dow_matrix": month_dow,
        },
        "yearly": yearly_rows,
        "quarterly": quarterly_rows,
        "monthly": monthly_rows,
        "race": race_data,
        "daily_compact": {
            "start": f"{START_YEAR}-01-01",
            "releases": daily_df["releases"].tolist(),
        },
    }

    with open(OUT_DIR / "summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, separators=(",", ":"))

    cleaning_log = {k: v for k, v in summary["meta"].items()}
    with open(OUT_DIR / "steam_cleaning_log.json", "w", encoding="utf-8") as f:
        json.dump(cleaning_log, f, indent=2, ensure_ascii=False)

    print("=== CLEANING LOG ===")
    for k, v in cleaning_log.items():
        print(f"  {k}: {v}")
    print("\n=== OUTPUT FILE SIZES ===")
    for p in sorted(OUT_DIR.iterdir()):
        print(f"  {p.name:32s} {p.stat().st_size:>10,} bytes")


if __name__ == "__main__":
    main()
