"""Enrich Steam JSON files with verified header_image URLs and build file://-safe atlas_bundle.js."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
RAW_PARQUET = ROOT / "data_raw" / "steam_games.parquet"

FEATURED_APP_IDS = ["4000", "105600", "578080", "2358720"]  # Garry's Mod (2006), Terraria (2011), PUBG (2017), Black Myth: Wukong (2024)


def main() -> None:
    df = pd.read_parquet(RAW_PARQUET, columns=["appID", "name", "release_date", "price", "positive", "negative", "header_image"])
    df["appID"] = df["appID"].astype(str)
    img_map = dict(zip(df["appID"], df["header_image"].fillna("").astype(str)))

    summary = json.loads((DATA_DIR / "summary.json").read_text(encoding="utf-8"))
    drilldown = json.loads((DATA_DIR / "drilldown_games.json").read_text(encoding="utf-8"))
    notable = json.loads((DATA_DIR / "notable_games.json").read_text(encoding="utf-8"))

    # Add real header_image URLs to notable games and drilldown items
    for g in notable:
        g["img"] = img_map.get(str(g["id"]), "")
    for ym, items in drilldown.items():
        for g in items:
            g["img"] = img_map.get(str(g["id"]), "")

    # Build real featured era shelf (4 iconic games from 2006, 2011, 2017, 2024)
    featured = []
    for aid in FEATURED_APP_IDS:
        row = df[df["appID"] == aid]
        if len(row):
            r = row.iloc[0]
            dt = pd.to_datetime(r["release_date"], format="mixed")
            pos = int(r["positive"])
            neg = int(r["negative"])
            tot = pos + neg
            featured.append(
                {
                    "id": aid,
                    "name": str(r["name"]),
                    "year": int(dt.year),
                    "price": round(float(r["price"]), 2),
                    "reviews": tot,
                    "pos_pct": round((pos / tot) * 100, 1) if tot > 0 else None,
                    "img": str(r["header_image"] or ""),
                }
            )
    summary["featured_games"] = featured

    (DATA_DIR / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (DATA_DIR / "drilldown_games.json").write_text(json.dumps(drilldown, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (DATA_DIR / "notable_games.json").write_text(json.dumps(notable, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # Build JS bundle so direct file:// double-click works without CORS failures
    bundle_payload = {"summary": summary, "drilldown": drilldown, "notable": notable}
    bundle_js = "window.__STEAM_ATLAS_DATA__=" + json.dumps(bundle_payload, ensure_ascii=False, separators=(",", ":")) + ";\n"
    bundle_path = DATA_DIR / "atlas_bundle.js"
    bundle_path.write_text(bundle_js, encoding="utf-8")

    print("Featured games:", [(f["id"], f["name"], f["year"], f["pos_pct"]) for f in featured])
    print("Sizes:")
    for p in ["summary.json", "drilldown_games.json", "notable_games.json", "atlas_bundle.js"]:
        fp = DATA_DIR / p
        print(f"  {p:24s} {fp.stat().st_size:>10,} bytes")


if __name__ == "__main__":
    main()
