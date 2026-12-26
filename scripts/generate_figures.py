"""Generate publication-grade static figures and animations for notebook, report, and slides."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib import animation
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
FIG_DIR = ROOT / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

# Match archival broadsheet palette from DESIGN.md
PAPER = "#F6F3EC"
PLATE = "#FFFFFF"
INK = "#171C24"
MUTED = "#4B5563"
RULE = "#CFC8B8"
SLATE = "#1F364D"
SAGE = "#246363"
OCHRE = "#8F561A"
PLUM = "#6B3FA0"
ASH = "#4D5966"
VERMILION = "#B83222"
FOREST = "#2C6E3B"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Segoe UI", "Calibri", "Arial", "DejaVu Sans"],
    "axes.edgecolor": RULE,
    "axes.linewidth": 0.9,
    "axes.facecolor": PLATE,
    "figure.facecolor": PAPER,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.titlecolor": INK,
    "axes.labelsize": 10,
    "axes.labelcolor": MUTED,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "grid.color": "#E5E0D5",
    "grid.linewidth": 0.7,
    "text.parse_math": False,
    "savefig.dpi": 200,
    "savefig.facecolor": PAPER,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.18,
})

MONTH_SHORT = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def clean_axes(ax: plt.Axes) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(RULE)
    ax.spines["bottom"].set_color(RULE)
    ax.grid(axis="y", color="#E5E0D5", linewidth=0.7, zorder=0)
    ax.set_axisbelow(True)


def space_labels(targets: list[float], min_gap: float, y_min: float, y_max: float) -> list[float]:
    order = np.argsort(targets)
    ys = np.array([np.clip(targets[i], y_min, y_max) for i in order], dtype=float)
    for k in range(1, len(ys)):
        if ys[k] - ys[k - 1] < min_gap:
            ys[k] = ys[k - 1] + min_gap
    if len(ys) and ys[-1] > y_max:
        ys[-1] = y_max
        for k in range(len(ys) - 2, -1, -1):
            if ys[k + 1] - ys[k] < min_gap:
                ys[k] = ys[k + 1] - min_gap
    out = [0.0] * len(targets)
    for pos, orig_idx in enumerate(order):
        out[orig_idx] = float(ys[pos])
    return out


def make_fig0_pipeline(log: dict) -> None:
    labels = [
        "Snapshot Mentah\n(parquet)",
        "Hapus Playtest\n($0 & 0 ulasan)",
        "Kecualikan\nPra-2006",
        "Kecualikan\nParsial 2026",
        "Dataset Bersih\n(2006-2025)",
    ]
    vals = [
        log["raw_rows"],
        -log["playtest_removed"],
        -log["pre_2006_excluded"],
        -log["post_2025_excluded"],
        log["clean_rows"],
    ]
    bottoms = [
        0,
        log["raw_rows"] - log["playtest_removed"],
        log["raw_rows"] - log["playtest_removed"] - log["pre_2006_excluded"],
        log["clean_rows"],
        0,
    ]
    heights = [abs(v) for v in vals]
    colors = [SLATE, VERMILION, OCHRE, OCHRE, SAGE]

    fig, ax = plt.subplots(figsize=(9.5, 4.1))
    x = np.arange(len(labels))
    bars = ax.bar(x, heights, bottom=bottoms, width=0.58, color=colors, edgecolor=PLATE, linewidth=0.8, zorder=3)
    for i, (b, v, bot, h) in enumerate(zip(bars, vals, bottoms, heights)):
        txt = f"{v:,.0f}" if i in (0, 4) else f"{v:,.0f}"
        y_pos = bot + h + 2200
        ax.text(i, y_pos, txt.replace(",", "."), ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=INK)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylim(0, log["raw_rows"] * 1.15)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda y, _: f"{int(y):,}".replace(",", ".")))
    ax.set_ylabel("Jumlah Entri Game")
    ax.set_title("Pipeline Pembersihan Data: Steam Games Dataset (FronkonGames)", loc="left", pad=12)
    clean_axes(ax)
    fig.savefig(FIG_DIR / "fig0_data_pipeline.png")
    plt.close(fig)


def make_fig1_line(monthly: pd.DataFrame) -> None:
    dates = pd.to_datetime(monthly["ym"] + "-01")
    y = monthly["releases"].to_numpy()

    fig, ax = plt.subplots(figsize=(10.5, 4.6))
    ax.fill_between(dates, y, color=SLATE, alpha=0.11, zorder=2)
    ax.plot(dates, y, color=SLATE, linewidth=1.9, zorder=3)

    milestones = [
        ("2012-08-01", "Steam Greenlight\n(Agu 2012)", 750, "right"),
        ("2017-06-01", "Steam Direct\n(Jun 2017)", 1280, "center"),
        ("2020-03-01", "Awal Pandemi\n(Mar 2020)", 1680, "center"),
        ("2025-11-01", "Puncak: 2.253 rilis\n(Nov 2025)", 2460, "right"),
    ]
    for d_str, label, y_text, ha in milestones:
        dt = pd.Timestamp(d_str)
        idx = (dates - dt).abs().idxmin()
        pt_y = y[idx]
        ax.axvline(dates.iloc[idx], color=VERMILION if "Puncak" in label else RULE, linestyle="--", linewidth=1.0, zorder=1)
        ax.scatter([dates.iloc[idx]], [pt_y], color=VERMILION if "Puncak" in label else SLATE, s=34, zorder=4, edgecolor=PLATE, linewidth=0.9)
        ax.annotate(
            label,
            xy=(dates.iloc[idx], pt_y),
            xytext=(dates.iloc[idx], y_text),
            ha=ha,
            va="bottom",
            fontsize=8.3,
            color=VERMILION if "Puncak" in label else INK,
            fontweight="bold" if "Puncak" in label else "normal",
            arrowprops=dict(arrowstyle="-", color=RULE, lw=0.8),
        )

    ax.set_xlim(pd.Timestamp("2005-09-01"), pd.Timestamp("2026-06-01"))
    ax.set_ylim(0, 2900)
    ax.xaxis.set_major_locator(mdates.YearLocator(2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{int(v):,}".replace(",", ".")))
    ax.set_ylabel("Jumlah Rilis Baru / Bulan")
    ax.set_xlabel("Tahun Rilis")
    ax.set_title("Line Plot: Laju Rilis Game Baru Steam per Bulan (2006 sampai 2025, n = 240 bulan)", loc="left", pad=12)
    clean_axes(ax)
    fig.text(0.01, -0.02, "Sumber: Steam Games Dataset (FronkonGames), 114.372 game bersih tanpa entri Playtest.", fontsize=8, color=MUTED)
    fig.savefig(FIG_DIR / "fig1_line_plot.png")
    plt.close(fig)


def make_fig2_area(yearly: pd.DataFrame) -> None:
    years = yearly["year"].to_numpy()
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.6), gridspec_kw={"width_ratios": [1.35, 1]})

    ax = axes[0]
    layers = [yearly["free"], yearly["budget"], yearly["mid"], yearly["premium"]]
    labels = ["Gratis ($0)", "Ekonomis (<$10)", "Menengah ($10-$30)", "Premium (>$30)"]
    colors = [SAGE, SLATE, OCHRE, VERMILION]
    ax.stackplot(years, *layers, labels=labels, colors=colors, alpha=0.88, edgecolor=PLATE, linewidth=0.6)
    ax.set_xlim(2006, 2025)
    ax.set_xticks(range(2006, 2026, 3))
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{int(v):,}".replace(",", ".")))
    ax.set_ylabel("Jumlah Rilis Tahunan")
    ax.set_xlabel("Tahun")
    ax.set_title("Stacked Area: Komposisi Segmen Harga", loc="left", pad=10)
    ax.legend(loc="upper left", frameon=True, facecolor=PLATE, edgecolor=RULE, fontsize=8.5)
    clean_axes(ax)

    ax2 = axes[1]
    cum = yearly["cumulative"].to_numpy()
    ax2.fill_between(years, cum, color=SLATE, alpha=0.22, zorder=2)
    ax2.plot(years, cum, color=SLATE, linewidth=2.4, zorder=3)
    ax2.scatter([2025], [cum[-1]], color=VERMILION, s=42, zorder=4)
    ax2.annotate(
        f"Total 2025:\n{int(cum[-1]):,} game".replace(",", "."),
        xy=(2025, cum[-1]),
        xytext=(2020.2, cum[-1] * 0.87),
        ha="right",
        fontsize=9,
        fontweight="bold",
        color=VERMILION,
        arrowprops=dict(arrowstyle="->", color=VERMILION, lw=1.0),
    )
    half_idx = int(np.searchsorted(cum, cum[-1] / 2))
    ax2.axhline(cum[-1] / 2, color=RULE, linestyle=":", linewidth=1.0)
    ax2.text(2006.4, cum[-1] / 2 + 2500, f"50% katalog tercapai di {years[half_idx]}", fontsize=8, color=MUTED)
    ax2.set_xlim(2006, 2025.6)
    ax2.set_xticks(range(2006, 2026, 4))
    ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{int(v):,}".replace(",", ".")))
    ax2.set_ylabel("Akumulasi Total Game")
    ax2.set_xlabel("Tahun")
    ax2.set_title("Area Plot: Pertumbuhan Katalog Kumulatif", loc="left", pad=10)
    clean_axes(ax2)

    fig.suptitle("Volume dan Akumulasi Ekosistem Rilis Steam (2006 sampai 2025)", x=0.02, ha="left", fontsize=13.5, fontweight="bold", y=1.02)
    fig.savefig(FIG_DIR / "fig2_area_plot.png")
    plt.close(fig)


def make_fig3_multiple(yearly: pd.DataFrame) -> None:
    years = yearly["year"].to_numpy()
    genres = [
        ("Indie", SLATE),
        ("Casual", SAGE),
        ("Action", VERMILION),
        ("Adventure", OCHRE),
        ("Simulation", PLUM),
        ("Strategy", ASH),
    ]

    fig, ax = plt.subplots(figsize=(10.8, 5.2))
    end_vals = []
    for name, color in genres:
        vals = yearly[name].to_numpy()
        ax.plot(years, vals, color=color, linewidth=2.3, zorder=3)
        ax.scatter([years[-1]], [vals[-1]], color=color, s=30, zorder=4)
        end_vals.append((name, float(vals[-1]), color))

    y_max = max(v for _, v, _ in end_vals) * 1.1
    placed = space_labels([v for _, v, _ in end_vals], min_gap=780, y_min=350, y_max=y_max - 400)
    for (name, val, color), y_lbl in zip(end_vals, placed):
        ax.plot([2025.08, 2025.45], [val, y_lbl], color=color, linewidth=0.9, alpha=0.6)
        ax.text(
            2025.55,
            y_lbl,
            f"{name} ({int(val):,})".replace(",", "."),
            va="center",
            ha="left",
            fontsize=9.2,
            fontweight="bold",
            color=color,
        )

    ax.set_xlim(2006, 2029.8)
    ax.set_ylim(0, y_max)
    ax.set_xticks(range(2006, 2026, 2))
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{int(v):,}".replace(",", ".")))
    ax.set_ylabel("Jumlah Rilis Tahunan")
    ax.set_xlabel("Tahun")
    ax.set_title("Multiple Time Series (Direct Labeling): Tren 6 Genre Utama Steam (2006 sampai 2025)", loc="left", pad=12)
    clean_axes(ax)
    fig.text(0.01, -0.02, "Catatan: Tanpa kotak legenda terpisah. Satu game dapat memiliki beberapa tag genre sekaligus.", fontsize=8, color=MUTED)
    fig.savefig(FIG_DIR / "fig3_multiple_time_series.png")
    plt.close(fig)


def make_fig4_seasonal(monthly: pd.DataFrame, daily: pd.DataFrame) -> None:
    pivot = monthly.pivot(index="year", columns="month", values="releases")
    pivot.columns = MONTH_SHORT

    fig = plt.figure(figsize=(12, 5.8))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.35, 1], wspace=0.26)

    ax1 = fig.add_subplot(gs[0, 0])
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list(
        "archival_heat", ["#F2EDE3", "#C8D6DF", "#638CA8", "#C68A40", "#B83222"]
    )
    sns.heatmap(
        np.sqrt(pivot),
        cmap=cmap,
        linewidths=0.6,
        linecolor=PLATE,
        cbar_kws={"label": "Akar Kuadrat Jumlah Rilis", "shrink": 0.85},
        ax=ax1,
    )
    # Mark Nov 2025 peak cell
    peak_y_idx = list(pivot.index).index(2025)
    ax1.add_patch(plt.Rectangle((10, peak_y_idx), 1, 1, fill=False, edgecolor=INK, linewidth=2.2))
    ax1.set_title("Heatmap Kepadatan Rilis (Skala Akar Kuadrat)", loc="left", pad=10)
    ax1.set_xlabel("Bulan")
    ax1.set_ylabel("Tahun")
    ax1.tick_params(axis="y", rotation=0)

    gs_r = gs[0, 1].subgridspec(2, 1, hspace=0.42)
    ax2 = fig.add_subplot(gs_r[0, 0])
    recent_years = [2021, 2022, 2023, 2024, 2025]
    pal = [RULE, ASH, OCHRE, SAGE, VERMILION]
    for yr, col in zip(recent_years, pal):
        sub = monthly[monthly["year"] == yr].sort_values("month")
        ax2.plot(sub["month"], sub["releases"], color=col, linewidth=2.4 if yr == 2025 else 1.5, label=str(yr))
    ax2.axvspan(9.6, 11.4, color=VERMILION, alpha=0.09, zorder=0)
    ax2.text(10.5, 2520, "Puncak\nOkt-Nov", ha="center", va="bottom", fontsize=7.6, color=VERMILION, fontweight="bold")
    ax2.set_xticks(range(1, 13))
    ax2.set_xticklabels(MONTH_SHORT, fontsize=8)
    ax2.set_ylim(0, 3350)
    ax2.set_ylabel("Rilis / Bulan")
    ax2.set_title("Seasonal Overlay (2021 sampai 2025)", loc="left", pad=8)
    ax2.legend(ncol=5, frameon=False, fontsize=7.6, loc="upper left", bbox_to_anchor=(0, 1.01))
    clean_axes(ax2)

    ax3 = fig.add_subplot(gs_r[1, 0])
    dow_labels = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]
    dow_avg = daily.groupby("dow")["releases"].mean().to_numpy()
    peak_d = int(np.argmax(dow_avg))
    bar_cols = [VERMILION if i == peak_d else SLATE for i in range(7)]
    ax3.bar(range(7), dow_avg, color=bar_cols, width=0.62, zorder=3)
    for i, v in enumerate(dow_avg):
        ax3.text(i, v + 0.5, f"{v:.1f}", ha="center", va="bottom", fontsize=8, color=INK)
    ax3.set_xticks(range(7))
    ax3.set_xticklabels(dow_labels, fontsize=8.5)
    ax3.set_ylim(0, max(dow_avg) * 1.25)
    ax3.set_ylabel("Rata-rata / Hari")
    ax3.set_title("Pola Hari Rilis dalam Minggu (2006 sampai 2025)", loc="left", pad=8)
    clean_axes(ax3)

    fig.suptitle("Pola Musiman dan Kepadatan Kalender Rilis Steam", x=0.03, ha="left", fontsize=13.5, fontweight="bold", y=0.98)
    fig.savefig(FIG_DIR / "fig4_seasonal_heatmap.png")
    plt.close(fig)


def make_fig5_ma(monthly: pd.DataFrame, daily: pd.DataFrame) -> None:
    fig, axes = plt.subplots(2, 1, figsize=(10.8, 7.6), gridspec_kw={"hspace": 0.36})

    # Panel A: Monthly MA-3 vs MA-12
    ax = axes[0]
    dates = pd.to_datetime(monthly["ym"] + "-01")
    y = monthly["releases"].to_numpy(dtype=float)
    ma3 = monthly["releases"].rolling(3).mean()
    ma12 = monthly["releases"].rolling(12).mean()
    nan12_end = dates.iloc[11]

    ax.axvspan(dates.iloc[0], nan12_end, facecolor=VERMILION, alpha=0.11, hatch="//", edgecolor=VERMILION, linewidth=0.5, zorder=1)
    ax.text(dates.iloc[14], 1020, "← Zona NaN MA-12\n    (11 bln awal hilang)", ha="left", va="center", fontsize=8.2, color=VERMILION, fontweight="bold")
    ax.plot(dates, y, color=ASH, alpha=0.45, linewidth=1.1, label="Data asli bulanan")
    ax.plot(dates, ma3, color=SAGE, linewidth=1.9, label="MA-3 (2 NaN awal)")
    ax.plot(dates, ma12, color=SLATE, linewidth=2.6, label="MA-12 (11 NaN awal)")
    std_raw = np.std(y)
    std_ma12 = np.std(ma12.dropna())
    ax.text(0.99, 0.08, f"Std asli: {std_raw:.1f}  |  Std MA-12: {std_ma12:.1f} (-{(std_raw - std_ma12)/std_raw*100:.1f}%)",
            transform=ax.transAxes, ha="right", fontsize=8.6, color=INK,
            bbox=dict(boxstyle="round,pad=0.35", facecolor=PAPER, edgecolor=RULE))
    ax.xaxis.set_major_locator(mdates.YearLocator(2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.set_ylabel("Rilis / Bulan")
    ax.set_title("A. Smoothing Bulanan: MA-3 vs MA-12 dan Trade-off Kehilangan Data Awal (NaN)", loc="left", pad=10)
    ax.legend(loc="upper center", ncol=3, frameon=True, facecolor=PLATE, edgecolor=RULE, fontsize=8.5, bbox_to_anchor=(0.45, 0.98))
    clean_axes(ax)

    # Panel B: Daily 2023-2025 MA-7 vs MA-30 vs MA-90
    ax2 = axes[1]
    d_sub = daily[daily["year"] >= 2023].reset_index(drop=True)
    d_dates = pd.to_datetime(d_sub["date"])
    d_y = d_sub["releases"].to_numpy(dtype=float)
    ma7 = d_sub["releases"].rolling(7).mean()
    ma30 = d_sub["releases"].rolling(30).mean()
    ma90 = d_sub["releases"].rolling(90).mean()

    ax2.axvspan(d_dates.iloc[0], d_dates.iloc[89], facecolor=VERMILION, alpha=0.11, hatch="//", edgecolor=VERMILION, linewidth=0.5, zorder=1)
    ax2.text(d_dates.iloc[44], 122, "Zona NaN\nMA-90\n(89 hari)", ha="center", va="center", fontsize=7.9, color=VERMILION, fontweight="bold")
    ax2.plot(d_dates, d_y, color=ASH, alpha=0.32, linewidth=0.8, label="Data asli harian")
    ax2.plot(d_dates, ma7, color=OCHRE, linewidth=1.2, alpha=0.9, label="MA-7 (6 NaN)")
    ax2.plot(d_dates, ma30, color=SAGE, linewidth=2.0, label="MA-30 (29 NaN)")
    ax2.plot(d_dates, ma90, color=SLATE, linewidth=2.7, label="MA-90 (89 NaN)")
    d_std = np.std(d_y)
    d_std90 = np.std(ma90.dropna())
    ax2.text(0.99, 0.08, f"Std harian: {d_std:.1f}  |  Std MA-90: {d_std90:.1f} (-{(d_std - d_std90)/d_std*100:.1f}%)",
             transform=ax2.transAxes, ha="right", fontsize=8.6, color=INK,
             bbox=dict(boxstyle="round,pad=0.35", facecolor=PAPER, edgecolor=RULE))
    ax2.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax2.set_ylabel("Rilis / Hari")
    ax2.set_title("B. Smoothing Harian (2023 sampai 2025): MA-7, MA-30, dan MA-90", loc="left", pad=10)
    ax2.legend(loc="upper center", ncol=4, frameon=True, facecolor=PLATE, edgecolor=RULE, fontsize=8.3, bbox_to_anchor=(0.48, 0.99))
    clean_axes(ax2)

    fig.savefig(FIG_DIR / "fig5_trend_moving_average.png")
    plt.close(fig)


def make_fig6_fitting(monthly: pd.DataFrame) -> None:
    dates = pd.to_datetime(monthly["ym"] + "-01")
    t = np.arange(len(monthly), dtype=float)
    y = monthly["releases"].to_numpy(dtype=float)

    p1 = np.poly1d(np.polyfit(t, y, 1))(t)
    p2 = np.poly1d(np.polyfit(t, y, 2))(t)
    p3 = np.poly1d(np.polyfit(t, y, 3))(t)
    ec = np.polyfit(t, np.log1p(y), 1)
    y_exp = np.expm1(ec[0] * t + ec[1])

    def metrics(pred):
        ss_res = np.sum((y - pred) ** 2)
        ss_tot = np.sum((y - np.mean(y)) ** 2)
        r2 = 1 - ss_res / ss_tot
        rmse = np.sqrt(np.mean((y - pred) ** 2))
        return r2, rmse

    fig, axes = plt.subplots(2, 1, figsize=(10.6, 6.8), gridspec_kw={"height_ratios": [2.2, 1], "hspace": 0.28})
    ax = axes[0]
    ax.plot(dates, y, color=ASH, alpha=0.45, linewidth=1.2, label="Aktual bulanan")

    curves = [
        (p1, "Linear (Ordo 1)", SAGE, "--", 1.9),
        (p2, "Polinomial Ordo 2", OCHRE, "-.", 2.2),
        (p3, "Polinomial Ordo 3", SLATE, "-", 2.6),
        (y_exp, "Eksponensial (log1p)", VERMILION, ":", 2.1),
    ]
    for pred, name, col, ls, lw in curves:
        r2, rmse = metrics(pred)
        ax.plot(dates, pred, color=col, linestyle=ls, linewidth=lw, label=f"{name} | R²={r2:.4f}, RMSE={rmse:.1f}")

    ax.set_ylim(-50, 2650)
    ax.xaxis.set_major_locator(mdates.YearLocator(2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.set_ylabel("Rilis / Bulan")
    ax.set_title("Fitting Model Matematika pada Rilis Bulanan Steam (2006 sampai 2025)", loc="left", pad=10)
    ax.legend(loc="upper left", frameon=True, facecolor=PLATE, edgecolor=RULE, fontsize=8.4)
    clean_axes(ax)

    ax2 = axes[1]
    resid_p3 = y - p3
    ax2.axhline(0, color=INK, linewidth=0.9)
    ax2.bar(dates, resid_p3, width=22, color=np.where(resid_p3 >= 0, SLATE, VERMILION), alpha=0.72)
    ax2.xaxis.set_major_locator(mdates.YearLocator(2))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax2.set_ylabel("Residual (Aktual - Poly3)")
    ax2.set_title("Residual Model Polinomial Ordo 3 (memperlihatkan varians musiman & lonjakan 2024-2025)", loc="left", pad=8)
    clean_axes(ax2)

    fig.savefig(FIG_DIR / "fig6_trend_fitting.png")
    plt.close(fig)


def make_timeline_animation(yearly: pd.DataFrame, summary: dict) -> None:
    years = yearly["year"].to_numpy()
    releases = yearly["releases"].to_numpy()
    race = summary["race"]
    genre_cols = {
        "Indie": SLATE, "Casual": SAGE, "Action": VERMILION, "Adventure": OCHRE,
        "Simulation": PLUM, "Strategy": ASH, "RPG": FOREST, "Free To Play": "#1C5F80",
        "Early Access": "#8B425C", "Sports": "#5B6324", "Racing": "#7C4E24", "Massively Multiplayer": "#3A4A7A"
    }

    fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(11.2, 4.6), gridspec_kw={"width_ratios": [1.15, 1], "wspace": 0.34})
    fig.patch.set_facecolor(PAPER)

    def update(frame_idx: int):
        ax_l.clear()
        ax_r.clear()
        yr = int(years[frame_idx])

        ax_l.plot(years, releases, color=RULE, linewidth=1.2)
        ax_l.fill_between(years[: frame_idx + 1], releases[: frame_idx + 1], color=SLATE, alpha=0.14)
        ax_l.plot(years[: frame_idx + 1], releases[: frame_idx + 1], color=SLATE, linewidth=2.5)
        ax_l.scatter([yr], [releases[frame_idx]], color=VERMILION, s=55, zorder=5)
        ax_l.set_xlim(2005.5, 2025.8)
        ax_l.set_ylim(0, 24500)
        ax_l.set_xticks(range(2006, 2026, 4))
        ax_l.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{int(v):,}".replace(",", ".")))
        ax_l.set_title(f"Rilis Tahunan Steam ({yr}: {int(releases[frame_idx]):,})".replace(",", "."), loc="left", fontsize=11.5)
        clean_axes(ax_l)

        rec = race[frame_idx]["cumulative"]
        top6 = sorted(rec.items(), key=lambda kv: kv[1], reverse=True)[:6][::-1]
        names = [k for k, _ in top6]
        vals = [v for _, v in top6]
        cols = [genre_cols.get(k, SLATE) for k in names]
        ax_r.barh(names, vals, color=cols, height=0.62)
        max_x = max(top6[-1][1] * 1.25, 100)
        ax_r.set_xlim(0, max_x)
        for i, v in enumerate(vals):
            ax_r.text(v + max_x * 0.015, i, f"{v:,}".replace(",", "."), va="center", fontsize=8.5, color=INK)
        ax_r.set_title(f"Top 6 Genre Kumulatif s.d. {yr}", loc="left", fontsize=11.5)
        ax_r.spines["top"].set_visible(False)
        ax_r.spines["right"].set_visible(False)
        ax_r.grid(axis="x", color="#E5E0D5", linewidth=0.7)
        ax_r.set_axisbelow(True)

        fig.suptitle(f"Evolusi Katalog Steam 2006 sampai {yr} (FronkonGames Dataset)", x=0.03, ha="left", fontsize=13, fontweight="bold", y=0.99)

    frames = list(range(len(years))) + [len(years) - 1] * 4
    ani = animation.FuncAnimation(fig, update, frames=frames, interval=420, repeat=True)
    ani.save(FIG_DIR / "steam_timeline_animation.gif", writer=animation.PillowWriter(fps=2.4), dpi=130)
    try:
        ani.save(FIG_DIR / "steam_timeline_animation.mp4", writer=animation.FFMpegWriter(fps=2.4), dpi=150)
    except Exception as exc:
        print("MP4 export skipped:", exc)
    plt.close(fig)


def main() -> None:
    monthly = pd.read_csv(DATA_DIR / "steam_monthly_releases.csv")
    yearly = pd.read_csv(DATA_DIR / "steam_yearly_summary.csv")
    daily = pd.read_csv(DATA_DIR / "steam_daily_releases.csv")
    log = json.loads((DATA_DIR / "steam_cleaning_log.json").read_text(encoding="utf-8"))
    summary = json.loads((DATA_DIR / "summary.json").read_text(encoding="utf-8"))

    make_fig0_pipeline(log)
    make_fig1_line(monthly)
    make_fig2_area(yearly)
    make_fig3_multiple(yearly)
    make_fig4_seasonal(monthly, daily)
    make_fig5_ma(monthly, daily)
    make_fig6_fitting(monthly)
    make_timeline_animation(yearly, summary)

    print("Generated figures:")
    for p in sorted(FIG_DIR.iterdir()):
        print(f"  {p.name:36s} {p.stat().st_size:>10,} bytes")


if __name__ == "__main__":
    main()
