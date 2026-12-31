# Steam Release Atlas

> Dashboard visualisasi data deret waktu interaktif dan beranimasi dari 114.372 game terpublikasi di Steam (2006 sampai 2025) berdasarkan dataset publik FronkonGames.

Demo: https://tubes-visdat-iota.vercel.app

## Isi Dashboard
- Chart 1: Line Chart (`Chart.js`) menampilkan jumlah rilis game baru Steam per bulan, kuartal, dan tahun (2006 sampai 2025) lengkap dengan penanda tonggak Greenlight (2012), Steam Direct (2017), Pandemi (2020), dan puncak November 2025 (2.253 game).
- Chart 2: Stacked Area Chart (`Chart.js`) menampilkan komposisi segmen harga (Gratis, Ekonomis <$10, Menengah $10-$30, Premium >$30), pertumbuhan katalog kumulatif, dan dukungan sistem operasi (Windows, macOS, Linux).
- Chart 3: Multi-Line Chart (`Chart.js`) menampilkan perbandingan tren genre dengan direct labeling anti-tumpang tindih, filter chip genre, serta pilihan metrik (jumlah, pangsa %, rata-rata harga, dan % ulasan positif).
- Chart 4: Bar Chart (`Chart.js`) menampilkan rata-rata rilis per hari dalam minggu (Jumat 24,3/hari vs Sabtu 4,9/hari), dipadukan dengan overlay musiman bulanan (`Chart.js`) dan modul tambahan SVG (Heatmap drilldown ke 8 game nyata, Live Trend Lab Moving Average/NaN + fitting model, serta Genre Race 2006 sampai 2025).
- Fitur interaktif: tooltip saat hover di seluruh chart, toggle legend bawaan Chart.js, filter genre dan metrik, pencarian 180 game Steam teratas, pergantian skala (absolut/100% dan akar kuadrat/linear), serta modal drilldown heatmap dengan tautan langsung ke Steam Store.
- Animasi: animasi entrance bawaan Chart.js pada setiap chart, count-up angka KPI utama saat halaman dimuat, pemutaran linimasa (Play/Pause + kecepatan 0.5x sampai 2x + scrubber), sorotan tahun heatmap, dan balapan peringkat genre 2006 sampai 2025.

## Sumber Data
- Nama dataset: Steam Games Dataset (oleh FronkonGames)
- URL sumber (Kaggle): https://www.kaggle.com/datasets/fronkongames/steam-games-dataset
- URL mirror resmi (Hugging Face): https://huggingface.co/datasets/FronkonGames/steam-games-dataset

## Cara Jalankan di Lokal
```powershell
# Jalur A (static):
# Buka index.html langsung di browser (mendukung file:// melalui data/atlas_bundle.js) atau gunakan Live Server di VS Code.

# Jalur B (server lokal Python):
python -m http.server 8000
# Buka http://localhost:8000
```

## Teknologi
- Chart.js 4.4.1 (visualisasi utama: line, stacked area, multi-line, bar, seasonal overlay)
- HTML + CSS + JavaScript (antarmuka responsif, mode gelap/terang, modul SVG tambahan)
- Python (`pandas`, `numpy`, `matplotlib`, `seaborn`, `plotly`, `nbclient`) untuk preprocessing dan notebook analisis
- Vercel (deployment statis)

## Anggota
- Muhammad Haris Azmi (103012300044)
- Adika Ghivan Pratama (103012300212)
- Raihan Muhammad Althaf Husen (103012300139)
- Darrel Saverio (103012300426)

## Struktur Berkas Utama
| Komponen | Lokasi File |
|---|---|
| Dashboard Web (Vercel) | `index.html`, `styles.css`, `app.js`, `data/*.json`, `vercel.json` |
| Jupyter Notebook (`Run All`) | `notebook/Tugas_Besar_UAS_Visdat_Steam.ipynb` |
| Laporan Singkat (5 halaman PDF) | `report/Laporan_Tugas_Besar_UAS_Visdat.pdf` |
| Slide Presentasi (8 slide) | `slides/Presentasi_Tugas_Besar_UAS_Visdat.pptx` dan `.pdf` |
| Naskah Presentasi Live (10 menit) | `docs/Script_Presentasi_Live.md` |
| Deklarasi Penggunaan AI | `docs/DEKLARASI_AI.md` dan `report/Deklarasi_Penggunaan_AI.pdf` |
