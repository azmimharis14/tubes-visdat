"""Build and execute the complete runnable Jupyter Notebook for UAS CAK4XBB3 Visualisasi Data."""

from __future__ import annotations

from pathlib import Path

import nbformat as nbf
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parent.parent
NB_DIR = ROOT / "notebook"
NB_DIR.mkdir(parents=True, exist_ok=True)
NB_PATH = NB_DIR / "Tugas_Besar_UAS_Visdat_Steam.ipynb"


def md(text: str):
    return nbf.v4.new_markdown_cell(text.strip() + "\n")


def code(src: str):
    return nbf.v4.new_code_cell(src.strip() + "\n")


def build() -> nbf.NotebookNode:
    nb = nbf.v4.new_notebook()
    nb.metadata["kernelspec"] = {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3",
    }
    nb.metadata["language_info"] = {"name": "python", "version": "3.13"}

    cells = [
        md("""
# Analisis & Visualisasi Data Time Series: Ekosistem Rilis Game Steam (2006 sampai 2025)

**Tugas Besar Akhir Semester (UAS) | CAK4XBB3 Visualisasi Data**

| No | Nama Lengkap | NIM |
|---|---|---|
| 1 | Muhammad Haris Azmi | 103012300044 |
| 2 | Adika Ghivan Pratama | 103012300212 |
| 3 | Raihan Muhammad Althaf Husen | 103012300139 |
| 4 | Darrel Saverio | 103012300426 |

**Tautan Demo Interaktif & Animasi (Vercel):** https://tubes-visdat-iota.vercel.app

---

## 1. Pendahuluan

Steam adalah platform distribusi digital game PC terbesar di dunia sejak diluncurkan oleh Valve pada 2003. Selama dua dekade terakhir, ekosistem penerbitan game di Steam mengalami transformasi struktural: dari sistem kurasi manual tertutup menuju **Steam Greenlight (2012)** dan **Steam Direct (2017)** yang menurunkan hambatan publikasi secara drastis.

Topik ini menarik untuk dianalisis dengan pendekatan *time series* karena dinamika kebijakan platform, guncangan makro seperti pandemi COVID-19 (2020 sampai 2021), serta pertumbuhan komunitas pengembang independen terekam langsung pada stempel waktu rilis setiap game.

### Pertanyaan Analitis
1. Bagaimana pola dan laju perubahan jumlah rilis game Steam per bulan dan per tahun dari 2006 sampai 2025?
2. Bagaimana komposisi segmen harga (gratis, ekonomis, menengah, premium) dan akumulasi katalog berkembang sepanjang 20 tahun?
3. Genre mana yang paling mendominasi lonjakan rilis di Steam dan bagaimana perbandingan trennya tanpa efek *spaghetti chart*?
4. Apakah terdapat pola musiman bulanan atau preferensi hari rilis mingguan yang konsisten?
5. Bagaimana efek ukuran *window* Moving Average terhadap kehalusan kurva dan trade-off kehilangan data awal (NaN), serta model matematika mana yang paling akurat menangkap tren rilis?
"""),
        md("""
## 2. Sumber Data & Metodologi Pembersihan Data

- **Nama Dataset:** Steam Games Dataset (FronkonGames)
- **URL Kaggle (utama):** https://www.kaggle.com/datasets/fronkongames/steam-games-dataset
- **URL Mirror Resmi (akses publik):** https://huggingface.co/datasets/FronkonGames/steam-games-dataset (`data/train-00000-of-00001.parquet`)
- **Kode Scraper Resmi:** https://github.com/FronkonGames/Steam-Games-Scraper
- **Granularitas Waktu:** Harian (7.305 observasi), Bulanan (240 observasi), dan Tahunan (20 observasi)
- **Rentang Analisis Penuh:** `2006-01-01` sampai `2025-12-31`

### Catatan Reproduksibilitas
File CSV agregasi di folder `data/` dihasilkan langsung oleh skrip `scripts/process_steam_data.py` dari snapshot penuh `steam_games.parquet` (**124.146 entri**, rentang mentah `1997-06-30` s.d. `2026-09-08`). Pembersihan menyaring:
- **8.135 entri `Playtest`** (hasil verifikasi menunjukkan 100% berharga $0 dan 0 ulasan, sehingga bukan rilis komersial).
- **28 entri pra-2006** (katalog awal terbatas sebelum ekspansi penerbit pihak ketiga).
- **1.611 entri parsial 2026** (hanya mencakup awal tahun 2026 sehingga tidak adil dibandingkan tahun penuh).
- **Hasil akhir bersih:** **114.372 game terpublikasi** pada 20 tahun penuh (2006 sampai 2025).
"""),
        code("""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.ticker as mticker
import seaborn as sns
from matplotlib import animation
from IPython.display import HTML, display

# Resolve data directory whether notebook runs from notebook/ or project root
DATA_DIR = Path("../data") if Path("../data/steam_monthly_releases.csv").exists() else Path("data")

monthly = pd.read_csv(DATA_DIR / "steam_monthly_releases.csv")
yearly = pd.read_csv(DATA_DIR / "steam_yearly_summary.csv")
daily = pd.read_csv(DATA_DIR / "steam_daily_releases.csv")
cleaning_log = json.loads((DATA_DIR / "steam_cleaning_log.json").read_text(encoding="utf-8"))

monthly["date"] = pd.to_datetime(monthly["ym"] + "-01")
daily["date"] = pd.to_datetime(daily["date"])

# Palet archival broadsheet yang konsisten dengan web app Vercel
PAPER, PLATE, INK, MUTED, RULE = "#F6F3EC", "#FFFFFF", "#171C24", "#4B5563", "#CFC8B8"
SLATE, SAGE, OCHRE, PLUM, ASH, VERMILION = "#1F364D", "#246363", "#8F561A", "#6B3FA0", "#4D5966", "#B83222"

plt.rcParams.update({
    "axes.edgecolor": RULE,
    "axes.facecolor": PLATE,
    "figure.facecolor": PAPER,
    "axes.titlecolor": INK,
    "axes.labelcolor": MUTED,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "grid.color": "#E5E0D5",
    "grid.linewidth": 0.7,
    "text.parse_math": False,
    "figure.dpi": 120,
})

def clean_axes(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(RULE)
    ax.spines["bottom"].set_color(RULE)
    ax.grid(axis="y", zorder=0)
    ax.set_axisbelow(True)

print("=== RINGKASAN PEMBERSIHAN DATA ===")
for key in [
    "raw_rows", "unique_app_ids", "bad_dates", "playtest_removed",
    "playtest_with_price", "playtest_with_reviews", "pre_2006_excluded",
    "post_2025_excluded", "clean_rows", "price_outliers_over_100",
    "paid_games_clean", "free_games_clean", "median_paid_price", "mean_paid_price"
]:
    print(f"{key:26s}: {cleaning_log[key]}")

display(monthly.head(5))
print("Shape monthly:", monthly.shape, "| yearly:", yearly.shape, "| daily:", daily.shape)
"""),
        md("""
### Audit Data Kosong & Urutan Kronologis
Sebelum membuat grafik, kita pastikan seluruh deret waktu tersusun kronologis tanpa tanggal yang hilang (`NaN`) dan tanpa loncatan indeks waktu.
"""),
        code("""
# Verifikasi konsistensi kronologis
assert monthly["date"].is_monotonic_increasing, "Data bulanan belum urut!"
assert daily["date"].is_monotonic_increasing, "Data harian belum urut!"
assert (daily["date"].diff().dropna() == pd.Timedelta(days=1)).all(), "Ada hari yang hilang!"
assert monthly["releases"].isna().sum() == 0, "Ada NaN di rilis bulanan!"

print("Bulan pertama :", monthly["ym"].iloc[0], "| Bulan terakhir:", monthly["ym"].iloc[-1])
print("Jumlah hari   :", len(daily), "(kontinu tanpa celah)")
print("Total rilis   :", int(monthly["releases"].sum()), "(cocok dengan yearly:", int(yearly["releases"].sum()), ")")
print("Puncak tahunan:", cleaning_log["peak_year"])
print("Puncak bulanan:", cleaning_log["peak_month"])
print("Puncak harian :", cleaning_log["peak_day"])
"""),
        md("""
---

## 3. Visualisasi Time Series Wajib

### 3.1 Line Plot: Pola Utama Rilis Game Baru Steam per Bulan (2006 sampai 2025)
Grafik garis digunakan untuk membaca arah pertumbuhan utama, percepatan pascakebijakan Valve, dan anomali/puncak bulanan sepanjang 240 bulan.
"""),
        code("""
fig, ax = plt.subplots(figsize=(11, 4.7))
ax.fill_between(monthly["date"], monthly["releases"], color=SLATE, alpha=0.11, zorder=2)
ax.plot(monthly["date"], monthly["releases"], color=SLATE, linewidth=1.9, zorder=3)

milestones = [
    ("2012-08-01", "Steam Greenlight\\n(Agu 2012)", 740, "right", RULE, INK),
    ("2017-06-01", "Steam Direct\\n(Jun 2017)", 1280, "center", RULE, INK),
    ("2020-03-01", "Awal Pandemi\\n(Mar 2020)", 1680, "center", RULE, INK),
    ("2025-11-01", "Puncak: 2.253 rilis\\n(Nov 2025)", 2460, "right", VERMILION, VERMILION),
]

for d_str, label, y_text, ha, lcol, tcol in milestones:
    dt = pd.Timestamp(d_str)
    idx = (monthly["date"] - dt).abs().idxmin()
    pt_y = monthly.loc[idx, "releases"]
    ax.axvline(monthly.loc[idx, "date"], color=lcol, linestyle="--", linewidth=1.0, zorder=1)
    ax.scatter([monthly.loc[idx, "date"]], [pt_y], color=tcol, s=36, zorder=4, edgecolor=PLATE, linewidth=0.9)
    ax.annotate(
        label,
        xy=(monthly.loc[idx, "date"], pt_y),
        xytext=(monthly.loc[idx, "date"], y_text),
        ha=ha, va="bottom", fontsize=8.5, color=tcol,
        fontweight="bold" if "Puncak" in label else "normal",
        arrowprops=dict(arrowstyle="-", color=RULE, lw=0.8),
    )

ax.set_xlim(pd.Timestamp("2005-09-01"), pd.Timestamp("2026-06-01"))
ax.set_ylim(0, 2900)
ax.xaxis.set_major_locator(mdates.YearLocator(2))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{int(v):,}".replace(",", ".")))
ax.set_title("Line Plot: Laju Rilis Game Baru Steam per Bulan (2006 sampai 2025)", loc="left", fontweight="bold", pad=12)
ax.set_xlabel("Tahun Rilis")
ax.set_ylabel("Jumlah Rilis Baru / Bulan")
clean_axes(ax)
plt.tight_layout()
plt.show()
"""),
        md("""
**Insight 3.1:** Laju rilis bergerak dalam tiga rezim berbeda. Era 2006 sampai 2012 relatif datar, paling banyak 51 rilis per bulan, akibat kurasi manual yang ketat. Setelah peluncuran **Steam Greenlight (2012)** dan terutama **Steam Direct (2017)**, volume bulanan melesat dan sempat sedikit melandai pada 2019 (7.242 rilis pada 2019 dibanding 7.461 pada 2018), lalu berakselerasi tajam sejak 2020 hingga mencetak rekor **2.253 game dalam satu bulan pada November 2025**.
"""),
        md("""
### 3.2 Area Plot: Komposisi Segmen Harga (Stacked) & Akumulasi Katalog Kumulatif
Area plot menonjolkan besarnya volume kumulatif dan pergeseran proporsi segmen harga sepanjang dua dekade.
"""),
        code("""
years = yearly["year"].to_numpy()
fig, axes = plt.subplots(1, 2, figsize=(12, 4.7), gridspec_kw={"width_ratios": [1.3, 1]})

ax = axes[0]
ax.stackplot(
    years,
    yearly["free"], yearly["budget"], yearly["mid"], yearly["premium"],
    labels=["Gratis ($0)", "Ekonomis (<$10)", "Menengah ($10-$30)", "Premium (>$30)"],
    colors=[SAGE, SLATE, OCHRE, VERMILION],
    alpha=0.88, edgecolor=PLATE, linewidth=0.6
)
ax.set_xlim(2006, 2025)
ax.set_xticks(range(2006, 2026, 3))
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{int(v):,}".replace(",", ".")))
ax.set_title("Stacked Area: Komposisi Segmen Harga", loc="left", fontweight="bold", pad=10)
ax.set_xlabel("Tahun")
ax.set_ylabel("Jumlah Rilis Tahunan")
ax.legend(loc="upper center", ncol=3, frameon=True, facecolor=PLATE, edgecolor=RULE, fontsize=8.5, bbox_to_anchor=(0.45, 0.98))
clean_axes(ax)

ax2 = axes[1]
cum = yearly["cumulative"].to_numpy()
ax2.fill_between(years, cum, color=SLATE, alpha=0.22, zorder=2)
ax2.plot(years, cum, color=SLATE, linewidth=2.4, zorder=3)
ax2.scatter([2025], [cum[-1]], color=VERMILION, s=42, zorder=4)
half_idx = int(np.searchsorted(cum, cum[-1] / 2))
ax2.axhline(cum[-1] / 2, color=RULE, linestyle=":", linewidth=1.0)
ax2.text(2006.4, cum[-1] / 2 + 2500, f"50% katalog tercapai di {years[half_idx]}", fontsize=8.2, color=MUTED)
ax2.annotate(
    f"Total 2025:\\n{int(cum[-1]):,} game".replace(",", "."),
    xy=(2025, cum[-1]), xytext=(2019.8, cum[-1] * 0.85),
    ha="right", fontsize=9, fontweight="bold", color=VERMILION,
    arrowprops=dict(arrowstyle="->", color=VERMILION, lw=1.0)
)
ax2.set_xlim(2006, 2025.6)
ax2.set_xticks(range(2006, 2026, 4))
ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{int(v):,}".replace(",", ".")))
ax2.set_title("Area Plot: Pertumbuhan Katalog Kumulatif", loc="left", fontweight="bold", pad=10)
ax2.set_xlabel("Tahun")
ax2.set_ylabel("Akumulasi Total Game")
clean_axes(ax2)

plt.tight_layout()
plt.show()

last_y = yearly.iloc[-1]
print(f"2025 breakdown -> Gratis: {int(last_y['free']):,} ({last_y['free']/last_y['releases']*100:.1f}%) | "
      f"<$10: {int(last_y['budget']):,} ({last_y['budget']/last_y['releases']*100:.1f}%) | "
      f"$10-$30: {int(last_y['mid']):,} ({last_y['mid']/last_y['releases']*100:.1f}%) | "
      f">$30: {int(last_y['premium']):,} ({last_y['premium']/last_y['releases']*100:.1f}%)")
"""),
        md("""
**Insight 3.2:** Sebanyak **56,4%** dari seluruh 114.372 game yang terpublikasi antara 2006 sampai 2025 muncul sejak 2022 (dan 65,5% sejak 2021). Di saat yang sama, lapisan game **Gratis ($0)** dan **Ekonomis (<$10)** mendominasi hampir seluruh ekspansi tahunan, mencerminkan pergeseran ekosistem Steam menuju pasar bervolume tinggi dengan harga masuk yang rendah (median harga game berbayar hanya **$3,49**).
"""),
        md("""
### 3.3 Multiple Time Series: Perbandingan 6 Genre Utama dengan *Direct Labeling*
Sesuai ketentuan tugas, perbandingan multi-seri menempatkan **label langsung di ujung kanan garis (direct labeling)** tanpa kotak legenda terpisah agar pembaca tidak perlu bolak-balik mencari warna dan grafik terhindar dari *spaghetti chart*.
"""),
        code("""
def space_labels(targets, min_gap, y_min, y_max):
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

genres_plot = [
    ("Indie", SLATE), ("Casual", SAGE), ("Action", VERMILION),
    ("Adventure", OCHRE), ("Simulation", PLUM), ("Strategy", ASH),
]

fig, ax = plt.subplots(figsize=(11, 5.3))
end_vals = []
for name, color in genres_plot:
    vals = yearly[name].to_numpy()
    ax.plot(years, vals, color=color, linewidth=2.3, zorder=3)
    ax.scatter([years[-1]], [vals[-1]], color=color, s=30, zorder=4)
    end_vals.append((name, float(vals[-1]), color))

y_max = max(v for _, v, _ in end_vals) * 1.1
placed = space_labels([v for _, v, _ in end_vals], min_gap=780, y_min=350, y_max=y_max - 400)
for (name, val, color), y_lbl in zip(end_vals, placed):
    ax.plot([2025.08, 2025.45], [val, y_lbl], color=color, linewidth=0.9, alpha=0.6)
    ax.text(2025.55, y_lbl, f"{name} ({int(val):,})".replace(",", "."),
            va="center", ha="left", fontsize=9.2, fontweight="bold", color=color)

ax.set_xlim(2006, 2029.8)
ax.set_ylim(0, y_max)
ax.set_xticks(range(2006, 2026, 2))
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{int(v):,}".replace(",", ".")))
ax.set_title("Multiple Time Series (Direct Labeling): 6 Genre Teratas Steam (2006 sampai 2025)", loc="left", fontweight="bold", pad=12)
ax.set_xlabel("Tahun")
ax.set_ylabel("Jumlah Rilis Tahunan (multi-label)")
clean_axes(ax)
plt.tight_layout()
plt.show()
"""),
        md("""
**Insight 3.3:** Tag **Indie** memimpin sejak 2013 dan menyumbang 80.552 dari 114.372 entri (70,4% katalog). Pada 2025, **Casual (10.119)** berada kokoh di urutan kedua, disusul **Adventure (8.370)** yang sedikit di atas **Action (8.024)**, menandakan pergeseran profil produksi Steam menuju game naratif dan kasual yang lebih ringkas. *(Catatan: satu game di Steam dapat membawa lebih dari satu tag genre.)*
"""),
        md("""
### 3.4 Seasonal Plot & Calendar Heatmap: Pola Musiman & Hari Rilis
Kombinasi heatmap Tahun x Bulan, *seasonal overlay* 5 tahun terakhir (2021 sampai 2025), serta rata-rata harian berdasarkan hari dalam minggu membantu memetakan kapan kepadatan rilis memuncak.
"""),
        code("""
month_short = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
pivot = monthly.pivot(index="year", columns="month", values="releases")
pivot.columns = month_short

fig = plt.figure(figsize=(12.2, 5.8))
gs = fig.add_gridspec(1, 2, width_ratios=[1.35, 1], wspace=0.25)

ax1 = fig.add_subplot(gs[0, 0])
cmap = matplotlib.colors.LinearSegmentedColormap.from_list(
    "archival_heat", ["#F2EDE3", "#C8D6DF", "#638CA8", "#C68A40", "#B83222"]
)
sns.heatmap(np.sqrt(pivot), cmap=cmap, linewidths=0.6, linecolor=PLATE,
            cbar_kws={"label": "Akar Kuadrat Jumlah Rilis", "shrink": 0.85}, ax=ax1)
peak_y_idx = list(pivot.index).index(2025)
ax1.add_patch(plt.Rectangle((10, peak_y_idx), 1, 1, fill=False, edgecolor=INK, linewidth=2.2))
ax1.set_title("Heatmap Kepadatan Rilis (Skala Akar Kuadrat)", loc="left", fontweight="bold", pad=10)
ax1.set_xlabel("Bulan")
ax1.set_ylabel("Tahun")
ax1.tick_params(axis="y", rotation=0)

gs_r = gs[0, 1].subgridspec(2, 1, hspace=0.44)
ax2 = fig.add_subplot(gs_r[0, 0])
for yr, col in zip([2021, 2022, 2023, 2024, 2025], [RULE, ASH, OCHRE, SAGE, VERMILION]):
    sub = monthly[monthly["year"] == yr].sort_values("month")
    ax2.plot(sub["month"], sub["releases"], color=col, linewidth=2.4 if yr == 2025 else 1.5, label=str(yr))
ax2.axvspan(9.6, 11.4, color=VERMILION, alpha=0.09, zorder=0)
ax2.text(10.5, 2520, "Puncak\\nOkt-Nov", ha="center", va="bottom", fontsize=7.6, color=VERMILION, fontweight="bold")
ax2.set_xticks(range(1, 13))
ax2.set_xticklabels(month_short, fontsize=8)
ax2.set_ylim(0, 3350)
ax2.set_ylabel("Rilis / Bulan")
ax2.set_title("Seasonal Overlay (2021 sampai 2025)", loc="left", fontweight="bold", pad=8)
ax2.legend(ncol=5, frameon=False, fontsize=7.6, loc="upper left", bbox_to_anchor=(0, 1.01))
clean_axes(ax2)

ax3 = fig.add_subplot(gs_r[1, 0])
dow_labels = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]
dow_avg = daily.groupby("dow")["releases"].mean().to_numpy()
peak_d = int(np.argmax(dow_avg))
ax3.bar(range(7), dow_avg, color=[VERMILION if i == peak_d else SLATE for i in range(7)], width=0.62, zorder=3)
for i, v in enumerate(dow_avg):
    ax3.text(i, v + 0.5, f"{v:.1f}", ha="center", va="bottom", fontsize=8, color=INK)
ax3.set_xticks(range(7))
ax3.set_xticklabels(dow_labels, fontsize=8.5)
ax3.set_ylim(0, max(dow_avg) * 1.25)
ax3.set_ylabel("Rata-rata / Hari")
ax3.set_title("Pola Hari Rilis dalam Minggu (2006 sampai 2025)", loc="left", fontweight="bold", pad=8)
clean_axes(ax3)

plt.tight_layout()
plt.show()

print("Rata-rata rilis per hari:", dict(zip(dow_labels, np.round(dow_avg, 2))))
"""),
        md("""
**Insight 3.4:** Ditemukan dua pola musiman:
1. **Musiman Tahunan:** Sejak 2022, dua bulan terpadat konsisten **Oktober dan November**, menjelang musim diskon *Autumn Sale* dan *Winter Sale*. Pada rata-rata 2021 sampai 2025, rilis sedikit turun di Desember dan paling rendah di Januari dan Februari.
2. **Musiman Mingguan:** Pengembang menghindari akhir pekan; rilis terkonsentrasi pada **hari kerja (khususnya Kamis dan Jumat)** untuk memaksimalkan eksposur halaman depan toko dan liputan media sebelum akhir pekan.
"""),
        md("""
---

## 4. Analisis Tren (Wajib): Moving Average & Fitting Model Matematika

### 4.1 Moving Average Multi-Window & Trade-off Kehilangan Data Awal (NaN)
Kita menguji **dua granularitas** sekaligus:
- **Bulanan (2006 sampai 2025):** `MA-3` (menangkap pola kuartalan) dan `MA-12` (menghapus musiman tahunan penuh).
- **Harian (2023 sampai 2025):** `MA-7` (menghapus efek mingguan), `MA-30` (siklus bulanan), dan `MA-90` (siklus kuartalan).

> **Catatan Trade-off (NaN Loss):** Untuk setiap ukuran window `w`, sebanyak **`w - 1` observasi pertama menjadi `NaN`** karena jendela belum memiliki cukup riwayat untuk dirata-rata. Semakin besar `w`, kurva semakin halus (simpangan baku turun drastis), tetapi informasi awal yang hilang semakin panjang dan titik puncak cenderung bergeser ke kanan (*phase lag*).
"""),
        code("""
fig, axes = plt.subplots(2, 1, figsize=(11, 7.6), gridspec_kw={"hspace": 0.36})

# Panel A: Bulanan
ax = axes[0]
y_m = monthly["releases"].to_numpy(dtype=float)
ma3 = monthly["releases"].rolling(3).mean()
ma12 = monthly["releases"].rolling(12).mean()
ax.axvspan(monthly["date"].iloc[0], monthly["date"].iloc[11],
           facecolor=VERMILION, alpha=0.12, hatch="//", edgecolor=VERMILION, linewidth=0.6, zorder=1)
ax.text(monthly["date"].iloc[14], 1020, "← Zona NaN MA-12\\n    (11 bln hilang)", ha="left", va="center",
        fontsize=8.2, color=VERMILION, fontweight="bold")
ax.plot(monthly["date"], y_m, color=ASH, alpha=0.45, linewidth=1.1, label="Aktual bulanan")
ax.plot(monthly["date"], ma3, color=SAGE, linewidth=1.9, label=f"MA-3 ({ma3.isna().sum()} NaN awal)")
ax.plot(monthly["date"], ma12, color=SLATE, linewidth=2.6, label=f"MA-12 ({ma12.isna().sum()} NaN awal)")
std_m = np.std(y_m)
std_ma12 = np.std(ma12.dropna())
ax.text(0.99, 0.08, f"Std asli: {std_m:.1f} | Std MA-12: {std_ma12:.1f} (-{(std_m-std_ma12)/std_m*100:.1f}%)",
        transform=ax.transAxes, ha="right", fontsize=8.6, color=INK,
        bbox=dict(boxstyle="round,pad=0.35", facecolor=PAPER, edgecolor=RULE))
ax.set_title("A. Moving Average Bulanan: MA-3 vs MA-12", loc="left", fontweight="bold", pad=10)
ax.set_ylabel("Rilis / Bulan")
ax.legend(loc="upper center", ncol=3, frameon=True, facecolor=PLATE, edgecolor=RULE, fontsize=8.5, bbox_to_anchor=(0.45, 0.98))
clean_axes(ax)

# Panel B: Harian 2023-2025
ax2 = axes[1]
d_sub = daily[daily["year"] >= 2023].reset_index(drop=True)
y_d = d_sub["releases"].to_numpy(dtype=float)
ma7 = d_sub["releases"].rolling(7).mean()
ma30 = d_sub["releases"].rolling(30).mean()
ma90 = d_sub["releases"].rolling(90).mean()
ax2.axvspan(d_sub["date"].iloc[0], d_sub["date"].iloc[89],
            facecolor=VERMILION, alpha=0.12, hatch="//", edgecolor=VERMILION, linewidth=0.6, zorder=1)
ax2.text(d_sub["date"].iloc[44], 122, "Zona NaN\\nMA-90\\n(89 hr)", ha="center", va="center",
         fontsize=7.9, color=VERMILION, fontweight="bold")
ax2.plot(d_sub["date"], y_d, color=ASH, alpha=0.32, linewidth=0.8, label="Aktual harian")
ax2.plot(d_sub["date"], ma7, color=OCHRE, linewidth=1.2, alpha=0.9, label=f"MA-7 ({ma7.isna().sum()} NaN)")
ax2.plot(d_sub["date"], ma30, color=SAGE, linewidth=2.0, label=f"MA-30 ({ma30.isna().sum()} NaN)")
ax2.plot(d_sub["date"], ma90, color=SLATE, linewidth=2.7, label=f"MA-90 ({ma90.isna().sum()} NaN)")
std_d = np.std(y_d)
std_ma90 = np.std(ma90.dropna())
ax2.text(0.99, 0.08, f"Std harian: {std_d:.1f} | Std MA-90: {std_ma90:.1f} (-{(std_d-std_ma90)/std_d*100:.1f}%)",
         transform=ax2.transAxes, ha="right", fontsize=8.6, color=INK,
         bbox=dict(boxstyle="round,pad=0.35", facecolor=PAPER, edgecolor=RULE))
ax2.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
ax2.set_title("B. Moving Average Harian (2023 sampai 2025): MA-7 vs MA-30 vs MA-90", loc="left", fontweight="bold", pad=10)
ax2.set_ylabel("Rilis / Hari")
ax2.legend(loc="upper center", ncol=4, frameon=True, facecolor=PLATE, edgecolor=RULE, fontsize=8.3, bbox_to_anchor=(0.48, 0.99))
clean_axes(ax2)

plt.show()

summary_ma = pd.DataFrame([
    {"Seri": "Bulanan", "Window": "MA-3", "NaN Awal": int(ma3.isna().sum()), "Persen Hilang": round(ma3.isna().mean()*100, 2), "Std Dev": round(float(ma3.dropna().std()), 2)},
    {"Seri": "Bulanan", "Window": "MA-12", "NaN Awal": int(ma12.isna().sum()), "Persen Hilang": round(ma12.isna().mean()*100, 2), "Std Dev": round(float(ma12.dropna().std()), 2)},
    {"Seri": "Harian (2023-2025)", "Window": "MA-7", "NaN Awal": int(ma7.isna().sum()), "Persen Hilang": round(ma7.isna().mean()*100, 2), "Std Dev": round(float(ma7.dropna().std()), 2)},
    {"Seri": "Harian (2023-2025)", "Window": "MA-30", "NaN Awal": int(ma30.isna().sum()), "Persen Hilang": round(ma30.isna().mean()*100, 2), "Std Dev": round(float(ma30.dropna().std()), 2)},
    {"Seri": "Harian (2023-2025)", "Window": "MA-90", "NaN Awal": int(ma90.isna().sum()), "Persen Hilang": round(ma90.isna().mean()*100, 2), "Std Dev": round(float(ma90.dropna().std()), 2)},
])
display(summary_ma)
"""),
        md("""
### 4.2 Fitting Model Matematika (`numpy.polyfit`) & Evaluasi Residual
Kita membandingkan 4 model parametrik pada data bulanan 2006 sampai 2025: **Linear (ordo 1)**, **Polinomial ordo 2**, **Polinomial ordo 3**, dan **Eksponensial (`log1p` lalu `expm1`)**.
"""),
        code("""
t = np.arange(len(monthly), dtype=float)
y = monthly["releases"].to_numpy(dtype=float)

c1 = np.polyfit(t, y, 1)
c2 = np.polyfit(t, y, 2)
c3 = np.polyfit(t, y, 3)
ce = np.polyfit(t, np.log1p(y), 1)

preds = {
    "Linear (Ordo 1)": (np.poly1d(c1)(t), SAGE, "--"),
    "Polinomial Ordo 2": (np.poly1d(c2)(t), OCHRE, "-."),
    "Polinomial Ordo 3": (np.poly1d(c3)(t), SLATE, "-"),
    "Eksponensial (log1p)": (np.expm1(ce[0] * t + ce[1]), VERMILION, ":"),
}

rows_eval = []
for name, (yp, _, _) in preds.items():
    ss_res = np.sum((y - yp) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    rows_eval.append({
        "Model": name,
        "R2": round(float(1 - ss_res / ss_tot), 4),
        "RMSE": round(float(np.sqrt(np.mean((y - yp) ** 2))), 2),
        "MAE": round(float(np.mean(np.abs(y - yp))), 2),
    })
eval_df = pd.DataFrame(rows_eval)
display(eval_df)

fig, axes = plt.subplots(2, 1, figsize=(11, 6.8), gridspec_kw={"height_ratios": [2.2, 1], "hspace": 0.3})
ax = axes[0]
ax.plot(monthly["date"], y, color=ASH, alpha=0.45, linewidth=1.2, label="Aktual bulanan")
for i, (name, (yp, col, ls)) in enumerate(preds.items()):
    r2_v, rmse_v = eval_df.loc[i, "R2"], eval_df.loc[i, "RMSE"]
    ax.plot(monthly["date"], yp, color=col, linestyle=ls, linewidth=2.2 if "Ordo 3" in name else 1.9,
            label=f"{name} | R²={r2_v:.4f}, RMSE={rmse_v:.1f}")
ax.set_ylim(-50, 2650)
ax.set_title("Perbandingan Fitting Model Matematika (2006 sampai 2025)", loc="left", fontweight="bold", pad=10)
ax.set_ylabel("Rilis / Bulan")
ax.legend(loc="upper center", ncol=3, frameon=True, facecolor=PLATE, edgecolor=RULE, fontsize=8.5, bbox_to_anchor=(0.45, 0.98))
clean_axes(ax)

resid_p3 = y - preds["Polinomial Ordo 3"][0]
ax2 = axes[1]
ax2.axhline(0, color=INK, linewidth=0.9)
ax2.bar(monthly["date"], resid_p3, width=22, color=np.where(resid_p3 >= 0, SLATE, VERMILION), alpha=0.72)
ax2.set_title("Residual Polinomial Ordo 3 (Aktual - Prediksi)", loc="left", fontweight="bold", pad=8)
ax2.set_ylabel("Residual")
clean_axes(ax2)
plt.show()
"""),
        md("""
**Insight 4.2:** Model **Polinomial Ordo 3** meraih `R² = 0,9694` (`RMSE = 93,64`) dan unggul tipis dari **Polinomial Ordo 2** (`R² = 0,9661`), jauh mengungguli Linear (`R² = 0,8280`) dan **Eksponensial (`R² = 0,4753`)**. Kegagalan model eksponensial terjadi karena setelah 2020 laju pertumbuhan Steam tidak lagi berlipat ganda dengan persentase tetap, melainkan mengikuti pola akselerasi kuadratik/kubik. Residual polinomial tetap menunjukkan lonjakan positif menjelang akhir tahun (efek musiman) dan deviasi tinggi di 2024 sampai 2025. **Peringatan ekstrapolasi:** polinomial ordo tinggi tidak boleh dipakai untuk meramal jauh ke masa depan tanpa batasan domain.
"""),
        md("""
---

## 5. Komponen Interaktif & Animasi (Kebutuhan UAS)

Untuk melengkapi versi **web interaktif & animasi di Vercel** (yang memiliki timeline scrubber, animasi *genre race*, drilldown klik sel heatmap ke game nyata, dan slider live Moving Average + NaN), bagian ini menyertakan **dua keluaran dinamis langsung di dalam notebook**:
1. **Grafik Plotly interaktif** (zoom, hover detail, range slider, tombol ganti skala).
2. **Animasi Matplotlib `FuncAnimation`** (evolusi kurva tahunan dan balapan peringkat 6 genre teratas 2006 sampai 2025).
"""),
        code("""
import plotly.graph_objects as go

fig_plotly = go.Figure()
fig_plotly.add_trace(go.Scatter(
    x=monthly["date"], y=monthly["releases"],
    mode="lines", name="Rilis Bulanan Aktual",
    line=dict(color=ASH, width=1.4),
    hovertemplate="%{x|%b %Y}: <b>%{y:,}</b> rilis<extra></extra>"
))
fig_plotly.add_trace(go.Scatter(
    x=monthly["date"], y=monthly["releases"].rolling(12).mean(),
    mode="lines", name="MA-12 Bulan",
    line=dict(color=SLATE, width=2.8),
    hovertemplate="%{x|%b %Y} (MA-12): <b>%{y:.1f}</b><extra></extra>"
))
fig_plotly.add_trace(go.Scatter(
    x=monthly["date"], y=np.poly1d(c3)(t),
    mode="lines", name="Polinomial Ordo 3",
    line=dict(color=OCHRE, width=2.2, dash="dash"),
    hovertemplate="%{x|%b %Y} (Poly-3): <b>%{y:.1f}</b><extra></extra>"
))
fig_plotly.update_layout(
    title="Eksplorasi Interaktif Rilis Bulanan Steam (2006 sampai 2025)",
    xaxis=dict(rangeslider=dict(visible=True), title="Periode"),
    yaxis=dict(title="Jumlah Rilis / Bulan"),
    template="plotly_white",
    paper_bgcolor=PAPER,
    plot_bgcolor=PLATE,
    height=460,
    hovermode="x unified",
)
fig_plotly.show()
"""),
        code("""
# Animasi HTML5 JS (interaktif play/pause/step langsung di dalam Jupyter / Colab)
summary_json = json.loads((DATA_DIR / "summary.json").read_text(encoding="utf-8"))
race = summary_json["race"]
yrs = yearly["year"].to_numpy()
rels = yearly["releases"].to_numpy()

genre_pal = {
    "Indie": SLATE, "Casual": SAGE, "Action": VERMILION, "Adventure": OCHRE,
    "Simulation": PLUM, "Strategy": ASH, "RPG": "#2C6E3B", "Free To Play": "#1C5F80",
    "Early Access": "#8B425C", "Sports": "#5B6324", "Racing": "#7C4E24", "Massively Multiplayer": "#3A4A7A"
}

fig_ani, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(10.5, 4.3), gridspec_kw={"width_ratios": [1.15, 1], "wspace": 0.36})
fig_ani.patch.set_facecolor(PAPER)

def animate_frame(i):
    ax_l.clear()
    ax_r.clear()
    yr = int(yrs[i])
    ax_l.plot(yrs, rels, color=RULE, linewidth=1.2)
    ax_l.fill_between(yrs[:i+1], rels[:i+1], color=SLATE, alpha=0.14)
    ax_l.plot(yrs[:i+1], rels[:i+1], color=SLATE, linewidth=2.4)
    ax_l.scatter([yr], [rels[i]], color=VERMILION, s=50, zorder=5)
    ax_l.set_xlim(2005.5, 2025.8)
    ax_l.set_ylim(0, 24500)
    ax_l.set_title(f"Rilis Tahunan ({yr}: {int(rels[i]):,})".replace(",", "."), loc="left", fontsize=11)
    clean_axes(ax_l)

    top6 = sorted(race[i]["cumulative"].items(), key=lambda kv: kv[1], reverse=True)[:6][::-1]
    names = [k for k, _ in top6]
    vals = [v for _, v in top6]
    ax_r.barh(names, vals, color=[genre_pal.get(k, SLATE) for k in names], height=0.62)
    mx = max(top6[-1][1] * 1.25, 100)
    ax_r.set_xlim(0, mx)
    for k, v in enumerate(vals):
        ax_r.text(v + mx * 0.015, k, f"{v:,}".replace(",", "."), va="center", fontsize=8.3, color=INK)
    ax_r.set_title(f"Top 6 Genre Kumulatif s.d. {yr}", loc="left", fontsize=11)
    ax_r.spines["top"].set_visible(False)
    ax_r.spines["right"].set_visible(False)
    ax_r.grid(axis="x", color="#E5E0D5", linewidth=0.7)
    ax_r.set_axisbelow(True)
    fig_ani.suptitle(f"Evolusi Katalog Steam 2006 sampai {yr}", x=0.03, ha="left", fontsize=12.5, fontweight="bold")

ani = animation.FuncAnimation(fig_ani, animate_frame, frames=len(yrs), interval=450)
js_html = ani.to_jshtml()
plt.close(fig_ani)
display(HTML(js_html))
"""),
        md("""
---

## 6. Kesimpulan

### Insight Kunci (6 Poin Berbasis Data Nyata)
1. **Akselerasi tiga rezim yang tajam:** Rilis tahunan melonjak dari **69 game (2006)** menjadi **21.713 game (2025)** setelah pembersihan Playtest, dengan titik belok paling tajam terjadi setelah Steam Greenlight (2012) dan Steam Direct (2017).
2. **Dampak pembersihan Playtest sangat signifikan:** Terdapat **8.135 entri Playtest** yang seluruhnya berharga $0 dan 0 ulasan. Menyaring entri tersebut mencegah distorsi puncak 2025 (menggeser bulan puncak dari Oktober menjadi **November 2025 sebanyak 2.253 rilis**).
3. **Mayoritas katalog modern adalah game terbaru dan terjangkau:** Sebanyak **56,4% total katalog 2006 sampai 2025** rilis sejak 2022 (mencapai titik tengah 50% pada 2022), dengan segmen Gratis (15,8%) dan game berbayar bermedian **$3,49** mendominasi pertumbuhan.
4. **Dominasi Indie dan pergeseran Casual/Adventure:** Tag **Indie** muncul pada **80.552 game (70,4%)**, sedangkan pada 2025 **Casual (10.119)** berada di posisi kedua dan **Adventure (8.370)** sedikit di atas **Action (8.024)**.
5. **Musiman ganda:** Sejak 2022 rilis memuncak pada **Oktober dan November** menjelang musim diskon besar Valve, serta terkonsentrasi pada **hari kerja (Kamis dan Jumat)** daripada akhir pekan.
6. **Model polinomial jauh mengungguli eksponensial:** Pada data bulanan 2006 sampai 2025, **Polinomial Ordo 3 (`R² = 0,9694`, `RMSE = 93,64`)** dan **Ordo 2 (`R² = 0,9661`)** menangkap kelengkungan pertumbuhan jauh lebih baik dibanding Linear (`R² = 0,8280`) maupun Eksponensial (`R² = 0,4753`).

### Kendala yang Dihadapi
- Kolom harga (`price`) pada dataset mencerminkan snapshot Steam Store saat pengambilan data sehingga tidak menangkap riwayat harga rilis awal maupun potongan diskon temporer.
- Terdapat 309 entri dengan harga ekstrem di atas $100 (hingga $999,98) yang harus dibatasi khusus saat menghitung rata-rata dan median harga.
- Data tahun 2026 pada file parquet belum lengkap (mayoritas hanya Januari 2026), sehingga kami memotong jendela analisis pada 20 tahun penuh (2006 sampai 2025).

### Pengembangan Lanjutan
- Menambahkan dekomposisi deret waktu (STL/SARIMA) untuk memisahkan komponen tren, musiman, dan residual secara formal.
- Menggabungkan data metrik pemain aktif historis (concurrent players) agar analisis tidak hanya mengukur sisi penawaran rilis, tetapi juga daya serap pasar.

---

## 7. Lembar Deklarasi Penggunaan Artificial Intelligence (AI)

> *“Saya, Muhammad Haris Azmi / 103012300044, Adika Ghivan Pratama / 103012300212, Raihan Muhammad Althaf Husen / 103012300139, dan Darrel Saverio / 103012300426, menyatakan bahwa kami **menggunakan** alat AI generatif dalam pengerjaan tugas ini. Seluruh interpretasi, insight, dan kesimpulan yang disampaikan merupakan hasil pemahaman kami sendiri.”*

| No | Nama Tools AI | Bagian yang Dibantu | Bentuk Bantuan / Tujuan Prompt | Tingkat Ketergantungan |
|---|---|---|---|---|
| 1 | Google Gemini | Eksplorasi & Preprocessing Data | Membantu menulis skrip Python pembersihan `steam_games.parquet` (deteksi 8.135 Playtest, 309 outlier harga >$100, agregasi harian/bulanan/tahunan) | Sedang |
| 2 | Google Gemini | Visualisasi Matplotlib, Seaborn, Plotly & Animasi | Membantu menyusun sintaks direct labeling tanpa tumpang tindih, area NaN `axvspan`, perbandingan `numpy.polyfit`, dan animasi `FuncAnimation` | Sedang |
| 3 | Google Gemini / Antigravity | Migrasi Chart.js, QA & Dokumen Akhir | Membantu memigrasikan chart utama web ke Chart.js 4.4.1 via CDN, verifikasi Chrome CDP, laporan 5 halaman, slide 8 halaman, dan naskah presentasi live | Sedang |
| 4 | Google Gemini (`share.gemini.google/MmBu1yACt0wS`) | Validasi Statistik & Pemahaman Kode Presentasi | Memvalidasi alasan pembersihan Playtest/outlier, menjelaskan `options.interaction` / `legend` / bug Proxy `TypeError` Chart.js 4, serta trade-off NaN MA dan risiko ekstrapolasi Poly-3 | Rendah |
| 5 | Claude | Review Kesesuaian Rubrik & Revisi | Membantu mengaudit kesesuaian proyek terhadap `Final_Project.pdf` dan menyusun daftar revisi `REVISI_UAS_Visdat.md` | Rendah |
| 6 | Claude (Claude Code) | Audit Akhir & Revisi Dokumen | Membantu mencocokkan klaim laporan, slide, notebook, dan naskah dengan data, lalu merevisi kalimat yang keliru, tampilan dashboard di HP, dan tata letak slide | Sedang |

**Metode Lampiran Screenshot Prompting:** Dikumpulkan pada **`report/Screenshot_AI_103012300044.pdf`** (opsi **b** pada Bagian 7 panduan `Final_Project.pdf`), berisi 6 halaman tangkapan layar resolusi tinggi sesi Google Gemini (`https://share.gemini.google/MmBu1yACt0wS`) dan 1 halaman tangkapan layar asli sesi Claude. Ringkasan log prompt tersedia pada `docs/DEKLARASI_AI.md`.

---

## 8. Daftar Pustaka & Referensi

1. FronkonGames. *Steam Games Dataset*. Kaggle. https://www.kaggle.com/datasets/fronkongames/steam-games-dataset
2. FronkonGames. *Steam Games Dataset (Official Mirror)*. Hugging Face. https://huggingface.co/datasets/FronkonGames/steam-games-dataset
3. FronkonGames. *Steam-Games-Scraper* (MIT License). GitHub. https://github.com/FronkonGames/Steam-Games-Scraper
4. McKinney, W. (2022). *Python for Data Analysis* (3rd ed.). O'Reilly Media.
5. Hunter, J. D. (2007). Matplotlib: A 2D Graphics Environment. *Computing in Science & Engineering*, 9(3), 90-95.
6. Waskom, M. (2021). seaborn: statistical data visualization. *Journal of Open Source Software*, 6(60), 3021.
"""),
    ]

    nb.cells = cells
    return nb


def main() -> None:
    nb = build()
    nbf.write(nb, NB_PATH)
    print(f"Wrote notebook: {NB_PATH}")

    # Execute end-to-end (Run All) to verify zero errors and embed real outputs
    client = NotebookClient(nb, timeout=180, kernel_name="python3", resources={"metadata": {"path": str(NB_DIR)}})
    client.execute()
    nbf.write(nb, NB_PATH)
    print(f"Executed cleanly and embedded outputs: {NB_PATH} ({NB_PATH.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
