"""Generate the 8-slide UAS presentation deck (.pptx and matching 8-page .pdf)."""

from __future__ import annotations

import subprocess
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = ROOT / "figures"
OUT_DIR = ROOT / "slides"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_PPTX = OUT_DIR / "Presentasi_Tugas_Besar_UAS_Visdat.pptx"
OUT_PDF = OUT_DIR / "Presentasi_Tugas_Besar_UAS_Visdat.pdf"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

LIVE_URL = "https://tubes-visdat-iota.vercel.app"
REPO_URL = "https://github.com/azmimharis14/tubes-visdat"
TOTAL_SLIDES = 8

# Cohesive palette aligned with the Steam Release Atlas archival light theme
PAPER = RGBColor(0xF1, 0xF4, 0xF7)
INSET = RGBColor(0xE6, 0xED, 0xF3)
PLATE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x17, 0x1F, 0x29)
MUTED = RGBColor(0x3F, 0x4F, 0x5E)
SUBTLE = RGBColor(0x53, 0x64, 0x75)
RULE = RGBColor(0xCA, 0xD4, 0xDF)
STEAM_DARK = RGBColor(0x17, 0x1A, 0x21)
STEAM_BLUE = RGBColor(0x14, 0x62, 0x94)
PEAK = RGBColor(0xB0, 0x35, 0x24)
OLIVE = RGBColor(0x33, 0x69, 0x1E)

SANS = "Segoe UI"
MONO = "Consolas"


def set_bg(slide, color=PAPER):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill_color, line_color=None, line_pt=0.75):
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    if line_color is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line_color
        shp.line.width = Pt(line_pt)
    return shp


def add_text(slide, x, y, w, h, text, size=14, color=INK, bold=False, font=SANS, align=PP_ALIGN.LEFT, line_spacing=1.2):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0)
    tf.margin_right = Inches(0)
    tf.margin_top = Inches(0)
    tf.margin_bottom = Inches(0)
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run.font.bold = bold
    run.font.name = font
    return tb


def add_bullets(slide, x, y, w, h, items, size=11.5, color=INK, space_after=7):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0)
    tf.margin_top = Inches(0)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.22
        r = p.add_run()
        r.text = f"•  {item}"
        r.font.size = Pt(size)
        r.font.color.rgb = color
        r.font.name = SANS
    return tb


def add_chrome(slide, slide_num: int, kicker: str, title: str):
    set_bg(slide, PAPER)
    add_rect(slide, 0, 0, 13.333, 0.08, STEAM_BLUE)
    add_text(slide, 0.55, 0.30, 8.5, 0.25, kicker, size=9.2, color=STEAM_BLUE, bold=True, font=MONO)
    add_text(slide, 11.4, 0.30, 1.38, 0.25, f"{slide_num:02d} / {TOTAL_SLIDES:02d}", size=9.2, color=SUBTLE, font=MONO, align=PP_ALIGN.RIGHT)
    add_text(slide, 0.55, 0.56, 12.23, 0.55, title, size=23, color=INK, bold=True, font=SANS)
    add_rect(slide, 0.55, 1.18, 12.23, 0.015, RULE)
    add_rect(slide, 0.55, 7.02, 12.23, 0.015, RULE)
    add_text(slide, 0.55, 7.08, 8.8, 0.26, "Steam Release Atlas | CAK4XBB3 Visualisasi Data | Chart.js 4.4.1 & Vercel", size=8.4, color=SUBTLE, font=SANS)
    add_text(slide, 9.5, 7.08, 3.28, 0.26, "n = 114.372 game (2006-2025)", size=8.4, color=SUBTLE, font=MONO, align=PP_ALIGN.RIGHT)


def add_image_fit(slide, path: Path, x, y, max_w, max_h):
    if not path.exists():
        add_rect(slide, x, y, max_w, max_h, INSET, RULE)
        add_text(slide, x + 0.2, y + max_h / 2 - 0.2, max_w - 0.4, 0.4, f"[{path.name} belum tersedia]", size=10, color=SUBTLE, align=PP_ALIGN.CENTER)
        return
    with Image.open(path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    fw = iw * ratio
    fh = ih * ratio
    ox = x + (max_w - fw) / 2
    oy = y + (max_h - fh) / 2
    add_rect(slide, ox - 0.04, oy - 0.04, fw + 0.08, fh + 0.08, PLATE, RULE, 0.75)
    slide.shapes.add_picture(str(path), Inches(ox), Inches(oy), width=Inches(fw), height=Inches(fh))


def build_pptx() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # SLIDE 1: Cover
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, STEAM_DARK)
    add_rect(s1, 0, 0, 0.22, 7.5, RGBColor(0x66, 0xC0, 0xF4))
    add_text(s1, 0.80, 0.92, 9.0, 0.35, "PROYEK AKHIR | CAK4XBB3 VISUALISASI DATA", size=10.5, color=RGBColor(0x66, 0xC0, 0xF4), bold=True, font=MONO)
    add_text(s1, 0.80, 1.38, 11.4, 1.5, "Steam Release Atlas\nDua Dekade Rilis Game Steam (2006 sampai 2025)", size=34, color=RGBColor(0xE8, 0xED, 0xF2), bold=True, line_spacing=1.18)
    add_text(s1, 0.80, 3.05, 9.4, 0.85, "Dashboard visualisasi data deret waktu interaktif dan beranimasi berbasis Chart.js 4.4.1 dari 114.372 game terpublikasi pada Steam Games Dataset (FronkonGames).", size=16, color=RGBColor(0xB8, 0xC6, 0xD4), line_spacing=1.35)
    add_rect(s1, 0.80, 4.25, 11.7, 0.018, RGBColor(0x3D, 0x4E, 0x61))

    members = [
        ("Muhammad Haris Azmi", "103012300044"),
        ("Adika Ghivan Pratama", "103012300212"),
        ("Raihan Muhammad Althaf Husen", "103012300139"),
        ("Darrel Saverio", "103012300426"),
    ]
    for i, (nm, nim) in enumerate(members):
        col_x = 0.80 + (i % 2) * 5.85
        row_y = 4.60 + (i // 2) * 0.78
        add_text(s1, col_x, row_y, 5.2, 0.30, nm, size=14.5, color=RGBColor(0xE8, 0xED, 0xF2), bold=True)
        add_text(s1, col_x, row_y + 0.30, 5.2, 0.24, f"NIM {nim}", size=11, color=RGBColor(0x8C, 0x9E, 0xB0), font=MONO)

    add_text(s1, 0.80, 6.45, 11.7, 0.30, f"Demo Live: {LIVE_URL}", size=10.2, color=RGBColor(0x66, 0xC0, 0xF4), font=MONO)
    add_text(s1, 0.80, 6.76, 11.7, 0.28, f"GitHub: {REPO_URL}", size=9.6, color=RGBColor(0x8C, 0x9E, 0xB0), font=MONO)

    # SLIDE 2: Pendahuluan & Dataset
    s2 = prs.slides.add_slide(blank)
    add_chrome(s2, 2, "01 / PENDAHULUAN & DATASET", "Tiga Rezim Kebijakan Steam & Pipeline Data Nyata")
    add_image_fit(s2, FIG_DIR / "fig0_data_pipeline.png", 0.55, 1.42, 7.65, 3.65)
    add_rect(s2, 0.55, 5.28, 7.65, 1.48, INSET, RULE)
    add_text(s2, 0.78, 5.44, 7.2, 0.28, "Mengapa Steam Menarik? (Pertanyaan Analitis)", size=12.5, color=INK, bold=True)
    add_bullets(s2, 0.78, 5.76, 7.2, 0.92, [
        "Kurasi ketat (2006-2012) ke Greenlight (2012) dan Steam Direct (2017) memicu lonjakan rilis 315x.",
        "Menjawab: pola rilis utama, segmen harga, genre dominan, musiman ganda, dan akurasi model tren.",
    ], size=10.6, space_after=4)

    specs = [
        ("Sumber Data", "Steam Games Dataset (FronkonGames, MIT)"),
        ("URL Mirror", "huggingface.co/datasets/FronkonGames/steam-games-dataset"),
        ("Data Mentah", "124.146 entri unik (0 tanggal gagal parse)"),
        ("Playtest Dihapus", "8.135 entri ($0 dan 0 ulasan)"),
        ("Filter Jendela", "28 pra-2006 & 1.611 parsial 2026 disaring"),
        ("Data Bersih", "114.372 game | 240 bln | 7.305 hari kontinu"),
        ("Outlier Harga", "309 entri >$100 dibatasi untuk mean/median"),
    ]
    add_rect(s2, 8.45, 1.42, 4.33, 5.34, PLATE, RULE)
    for i, (k, v) in enumerate(specs):
        yy = 1.60 + i * 0.74
        add_text(s2, 8.68, yy, 3.88, 0.20, k.upper(), size=8.0, color=STEAM_BLUE, bold=True, font=MONO)
        add_text(s2, 8.68, yy + 0.20, 3.88, 0.40, v, size=10.5, color=INK)
        if i < len(specs) - 1:
            add_rect(s2, 8.68, yy + 0.64, 3.86, 0.01, RULE)

    # SLIDE 3: Chart.js 1 & 2 (Line + Stacked Area)
    s3 = prs.slides.add_slide(blank)
    add_chrome(s3, 3, "02 / VISUALISASI CHART.JS 1 & 2", "Line Plot Bulanan & Stacked Area Segmen Harga")
    add_image_fit(s3, FIG_DIR / "dashboard_line_chartjs.png", 0.55, 1.40, 6.02, 4.08)
    add_image_fit(s3, FIG_DIR / "dashboard_area_chartjs.png", 6.76, 1.40, 6.02, 4.08)
    add_rect(s3, 0.55, 5.64, 6.02, 1.14, INSET, RULE)
    add_text(s3, 0.76, 5.76, 5.6, 0.24, "Chart 1: Line Chart (Chart.js) | Laju Rilis", size=11, color=STEAM_BLUE, bold=True)
    add_text(s3, 0.76, 6.04, 5.6, 0.66, "Dari 69 game (2006) melonjak ke 21.713 (2025). Pembersihan Playtest menggeser rekor bulanan ke November 2025 (2.253 game); 2019 sempat turun -2,9% sebelum gelombang pandemi 2020.", size=10.1, color=INK, line_spacing=1.28)
    add_rect(s3, 6.76, 5.64, 6.02, 1.14, INSET, RULE)
    add_text(s3, 6.97, 5.76, 5.6, 0.24, "Chart 2: Stacked Area (Chart.js) | Harga & Volume", size=11, color=OLIVE, bold=True)
    add_text(s3, 6.97, 6.04, 5.6, 0.66, "Gratis ($0) menyumbang 15,8% katalog bersih (18.061 game) dan Ekonomis (<$10) terbesar sejak 2006. Median berbayar hanya $3,49; 56,4% katalog 2006-2025 terbit sejak 2022.", size=10.1, color=INK, line_spacing=1.28)

    # SLIDE 4: Chart.js 3 & 4 (Multi-Series Genre + Seasonal/Bar Chart)
    s4 = prs.slides.add_slide(blank)
    add_chrome(s4, 4, "02 / VISUALISASI CHART.JS 3 & 4", "Perbandingan Genre (Multi-Line) & Musiman (Bar + Heatmap)")
    add_image_fit(s4, FIG_DIR / "dashboard_multi_chartjs.png", 0.55, 1.40, 6.02, 4.08)
    add_image_fit(s4, FIG_DIR / "dashboard_seasonal_chartjs.png", 6.76, 1.40, 6.02, 4.08)
    add_rect(s4, 0.55, 5.64, 6.02, 1.14, INSET, RULE)
    add_text(s4, 0.76, 5.76, 5.6, 0.24, "Chart 3: Multi-Line Genre (Direct Labeling)", size=11, color=STEAM_BLUE, bold=True)
    add_text(s4, 0.76, 6.04, 5.6, 0.66, "Label langsung di ujung kanan menghilangkan kebingungan legenda. Indie memimpin (70,4% katalog; 15.378 pada 2025), diikuti Casual (10.119), lalu Adventure (8.370) sedikit di atas Action (8.024).", size=10.1, color=INK, line_spacing=1.28)
    add_rect(s4, 6.76, 5.64, 6.02, 1.14, INSET, RULE)
    add_text(s4, 6.97, 5.76, 5.6, 0.24, "Chart 4: Bar Chart Harian + Overlay & Heatmap", size=11, color=PEAK, bold=True)
    add_text(s4, 6.97, 6.04, 5.6, 0.66, "Musiman ganda: sejak 2022 puncak tahunan Okt-Nov menjelang Autumn/Winter Sale, dan puncak mingguan Jumat (24,3/hari) & Kamis (24,2/hari), hampir 5x lipat dibanding akhir pekan (~5/hari).", size=10.1, color=INK, line_spacing=1.28)

    # SLIDE 5: Analisis Tren (Moving Average + Fitting)
    s5 = prs.slides.add_slide(blank)
    add_chrome(s5, 5, "03 / ANALISIS TREN", "Trade-off Moving Average (NaN) & Perbandingan Model Fitting")
    add_image_fit(s5, FIG_DIR / "dashboard_trend_lab.png", 0.55, 1.42, 7.35, 4.75)
    add_rect(s5, 8.15, 1.42, 4.63, 2.38, PLATE, RULE)
    add_text(s5, 8.38, 1.60, 4.2, 0.28, "Trade-off Window Moving Average", size=13, color=STEAM_BLUE, bold=True)
    add_bullets(s5, 8.38, 1.96, 4.2, 1.72, [
        "Window w selalu menghasilkan w - 1 nilai NaN di awal seri.",
        "MA-12 bulanan: -8,6% simpangan baku, 11 bln awal hilang (4,6%).",
        "MA-24 bulanan (live lab): -16,3% volatilitas, 23 bln NaN (9,6%).",
        "MA-90 harian: -65,4% volatilitas, 89 hr awal NaN (8,1%).",
    ], size=10.2, space_after=6)

    add_rect(s5, 8.15, 3.98, 4.63, 2.20, INSET, RULE)
    add_text(s5, 8.38, 4.16, 4.2, 0.28, "Evaluasi Model numpy.polyfit (Bulanan)", size=13, color=INK, bold=True)
    add_bullets(s5, 8.38, 4.50, 4.2, 1.60, [
        "Polinomial Ordo 3 (Terbaik): R² = 0,9694 | RMSE = 93,64",
        "Polinomial Ordo 2: R² = 0,9661 | RMSE = 98,56",
        "Linear (Ordo 1): R² = 0,8280 | RMSE = 222,10",
        "Eksponensial: R² = 0,4753 (overestimate mulai 2022)",
    ], size=10.2, space_after=6)
    add_text(s5, 0.55, 6.32, 12.23, 0.45, "Catatan: Polinomial ordo tinggi cocok untuk menggambarkan bentuk historis 2006 sampai 2025, namun tidak disarankan untuk ekstrapolasi jangka panjang tanpa batasan domain.", size=10.5, color=MUTED)

    # SLIDE 6: Interaktif & Animasi
    s6 = prs.slides.add_slide(blank)
    add_chrome(s6, 6, "04 / INTERAKTIF & ANIMASI", "Tooltip, Filter, Legend Toggle, Drilldown & Animasi Live")
    add_image_fit(s6, FIG_DIR / "dashboard_line_tooltip.png", 0.55, 1.42, 3.90, 2.68)
    add_image_fit(s6, FIG_DIR / "dashboard_multi_filter_chartjs.png", 4.71, 1.42, 3.90, 2.68)
    add_image_fit(s6, FIG_DIR / "dashboard_drilldown_modal.png", 8.88, 1.42, 3.90, 2.68)
    add_text(s6, 0.55, 4.18, 3.90, 0.30, "1. Tooltip Hover Chart.js (Rilis & Kumulatif)", size=9.8, color=STEAM_BLUE, bold=True, align=PP_ALIGN.CENTER)
    add_text(s6, 4.71, 4.18, 3.90, 0.30, "2. Filter Chip Genre & Ganti Metrik (%)", size=9.8, color=STEAM_BLUE, bold=True, align=PP_ALIGN.CENTER)
    add_text(s6, 8.88, 4.18, 3.90, 0.30, "3. Modal Drilldown Heatmap (8 Game Nyata)", size=9.8, color=STEAM_BLUE, bold=True, align=PP_ALIGN.CENTER)

    add_rect(s6, 0.55, 4.68, 12.23, 2.08, PLATE, RULE)
    add_text(s6, 0.80, 4.86, 5.5, 0.30, "Fitur Interaktif (Minggu 12)", size=13, color=INK, bold=True)
    add_bullets(s6, 0.80, 5.20, 5.65, 1.45, [
        "Tooltip hover aktif bawaan Chart.js pada seluruh 5 canvas chart.",
        "Toggle dataset dengan klik legenda (Area Chart & Seasonal Overlay).",
        "Filter genre, metrik, skala (absolut/100%, sqrt/linear), & pencarian 180 game.",
        "Mode gelap/terang, navigasi keyboard (Tab/Enter/Escape), & state kosong/error.",
    ], size=10.3, space_after=5)
    add_rect(s6, 6.66, 4.90, 0.015, 1.66, RULE)
    add_text(s6, 6.92, 4.86, 5.5, 0.30, "Animasi (Minggu 13)", size=13, color=INK, bold=True)
    add_bullets(s6, 6.92, 5.20, 5.6, 1.45, [
        "Animasi entrance Chart.js saat halaman & filter chart dimuat ulang.",
        "Count-up angka KPI utama dari 0 ke nilai asli (114.372, 21.713, 2.253, $3,49).",
        "Pemutaran linimasa (Play/Pause 0.5x-2x), scrubber, & Genre Race 2006-2025.",
        "Menghormati prefers-reduced-motion untuk aksesibilitas.",
    ], size=10.3, space_after=5)

    # SLIDE 7: Deployment Vercel
    s7 = prs.slides.add_slide(blank)
    add_chrome(s7, 7, "05 / DEPLOYMENT & VERIFIKASI", "Publikasi Dashboard ke Vercel & Uji Lintas Perangkat")
    live_img = FIG_DIR / "vercel_live_browser.png"
    deploy_img = live_img if live_img.exists() else FIG_DIR / "vercel_desktop_preview.png"
    add_image_fit(s7, deploy_img, 0.55, 1.42, 7.10, 4.70)
    add_rect(s7, 7.92, 1.42, 4.86, 4.70, PLATE, RULE)
    add_text(s7, 8.16, 1.62, 4.4, 0.30, "Langkah Deployment ke Vercel", size=13.5, color=STEAM_BLUE, bold=True)
    add_bullets(s7, 8.16, 2.02, 4.4, 2.5, [
        "1. Push source code ke repository GitHub publik (data mentah dikecualikan via .gitignore).",
        "2. Atur vercel.json & .vercelignore (hanya index.html, style.css, app.js, data/*.json yang diunggah).",
        "3. Impor repo di vercel.com/new (Framework: Other, Output: root) lalu klik Deploy.",
        "4. Uji URL publik dari desktop, tablet, HP, dan jaringan lain.",
    ], size=10.5, space_after=10)
    add_rect(s7, 8.16, 4.66, 4.38, 0.015, RULE)
    add_text(s7, 8.16, 4.82, 4.4, 0.24, "URL AKTIF & REPOSITORY", size=8.5, color=PEAK, bold=True, font=MONO)
    add_text(s7, 8.16, 5.08, 4.4, 0.42, f"Live: {LIVE_URL}", size=10, color=INK, font=MONO)
    add_text(s7, 8.16, 5.50, 4.4, 0.42, f"Repo: {REPO_URL}", size=9.2, color=MUTED, font=MONO)
    add_text(s7, 0.55, 6.28, 12.23, 0.45, "Verifikasi QA Chrome CDP: Chart.js 4.4.1 aktif pada 5 canvas | 0 error konsol | 0 JS exception | Responsif 1440px, 820px, dan 390px tanpa horizontal overflow | Kontras WCAG AA.", size=10.2, color=OLIVE, bold=True)

    # SLIDE 8: Kesimpulan & Deklarasi AI
    s8 = prs.slides.add_slide(blank)
    add_chrome(s8, 8, "06 / KESIMPULAN & DEKLARASI AI", "Enam Insight Utama, Keterbatasan & Transparansi AI")
    add_text(s8, 0.55, 1.42, 7.0, 0.32, "Insight Kunci", size=15.5, color=INK, bold=True)
    add_bullets(s8, 0.55, 1.82, 7.05, 4.8, [
        "Rilis tahunan naik dari 69 (2006) ke 21.713 (2025) pasca-Greenlight dan Steam Direct.",
        "Pembersihan 8.135 Playtest mencegah distorsi 2025 dan menggeser puncak ke November 2025 (2.253).",
        "56,4% katalog 2006-2025 terbit sejak 2022; game gratis 15,8% & median berbayar $3,49.",
        "Indie mendominasi (70,4%); Casual (10.119) ke-2 dan Adventure (8.370) sedikit di atas Action (8.024).",
        "Musiman ganda: puncak tahunan Okt-Nov (sejak 2022) dan harian Kamis-Jumat (~24/hari vs ~5/hari akhir pekan).",
        "Model Polinomial Ordo 3 (R² = 0,9694) unggul jauh dibanding Linear (0,8280) & Eksponensial (0,4753).",
    ], size=11.4, space_after=11)

    add_rect(s8, 7.85, 1.42, 4.93, 2.25, INSET, RULE)
    add_text(s8, 8.10, 1.60, 4.45, 0.30, "Kendala & Pengembangan Lanjutan", size=13.5, color=INK, bold=True)
    add_bullets(s8, 8.10, 1.98, 4.45, 1.5, [
        "Harga berupa snapshot toko (bukan historis rilis); 309 outlier >$100 dibatasi.",
        "Selanjutnya: dekomposisi STL/SARIMA dan integrasi jumlah pemain aktif historis.",
    ], size=10.5, space_after=8)

    add_rect(s8, 7.85, 3.88, 4.93, 2.75, PLATE, STEAM_BLUE, 1.2)
    add_text(s8, 8.10, 4.08, 4.45, 0.30, "Deklarasi Penggunaan AI", size=13.5, color=STEAM_BLUE, bold=True)
    add_text(s8, 8.10, 4.46, 4.45, 1.95, "Kelompok menggunakan:\n• Google Gemini / Antigravity (Sedang): scripting preprocessing, visualisasi Chart.js/Matplotlib, QA CDP, & penataan dokumen.\n• Claude (Rendah-Sedang): review rubrik, audit klaim terhadap data, & revisi dokumen.\n\nSeluruh interpretasi & kesimpulan adalah pemahaman tim. Bukti screenshot asli dilampirkan pada Screenshot_AI_103012300044.", size=10.0, color=INK, line_spacing=1.36)

    prs.save(OUT_PPTX)
    print(f"Saved PPTX: {OUT_PPTX} ({OUT_PPTX.stat().st_size:,} bytes, {len(prs.slides)} slides)")


def build_slides_pdf() -> None:
    """Render an 8-page widescreen PDF synced with the 8-slide deck via Chrome headless."""
    fig_uri = FIG_DIR.resolve().as_uri()
    live_name = "vercel_live_browser.png" if (FIG_DIR / "vercel_live_browser.png").exists() else "vercel_desktop_preview.png"
    html = f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<title>Slide Presentasi 8 Halaman: Steam Release Atlas</title>
<style>
  @page {{ size: 338.67mm 190.5mm; margin: 0; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: 'Segoe UI', Arial, sans-serif; color: #171F29; background: #F1F4F7; }}
  .slide {{
    width: 338.67mm; height: 190.5mm;
    page-break-after: always; break-after: page;
    position: relative; padding: 12mm 14mm 12mm;
    background: #F1F4F7; overflow: hidden;
    display: flex; flex-direction: column;
    border-top: 2.2mm solid #146294;
  }}
  .slide:last-child {{ page-break-after: auto; break-after: auto; }}
  .cover {{ background: #171A21; color: #E8EDF2; border-top: none; border-left: 6mm solid #66C0F4; padding: 20mm 22mm; justify-content: space-between; }}
  .kicker {{ font-family: Consolas, monospace; font-size: 9pt; color: #146294; font-weight: 700; letter-spacing: 0.04em; }}
  .slide-top {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 2mm; }}
  .num {{ font-family: Consolas, monospace; font-size: 9pt; color: #536475; }}
  h2 {{ margin: 0 0 4mm; font-size: 22pt; color: #171F29; border-bottom: 0.4mm solid #CAD4DF; padding-bottom: 2.5mm; }}
  .body {{ flex: 1; display: flex; gap: 6mm; min-height: 0; }}
  .col {{ flex: 1; display: flex; flex-direction: column; gap: 3mm; min-width: 0; }}
  .img-box {{ background: #FFFFFF; border: 0.35mm solid #CAD4DF; padding: 2mm; flex: 1; display: flex; align-items: center; justify-content: center; min-height: 0; }}
  .img-box img {{ max-width: 100%; max-height: 100%; object-fit: contain; display: block; }}
  .note {{ background: #E6EDF3; border: 0.35mm solid #CAD4DF; padding: 3.5mm 4.5mm; font-size: 9.8pt; line-height: 1.4; }}
  .card {{ background: #FFFFFF; border: 0.35mm solid #CAD4DF; padding: 4mm 5mm; font-size: 10pt; line-height: 1.45; }}
  .foot {{ border-top: 0.35mm solid #CAD4DF; margin-top: 3mm; padding-top: 2mm; display: flex; justify-content: space-between; font-size: 8.2pt; color: #536475; }}
  ul {{ margin: 2mm 0 0 4.5mm; padding: 0; }}
  li {{ margin-bottom: 2mm; }}
  .mono {{ font-family: Consolas, monospace; }}
  .team {{ display: grid; grid-template-columns: 1fr 1fr; gap: 5mm; border-top: 0.4mm solid #3D4E61; padding-top: 7mm; }}
</style>
</head>
<body>
  <section class="slide cover">
    <div>
      <div class="mono" style="color:#66C0F4;font-size:10.5pt;font-weight:700;">PROYEK AKHIR | CAK4XBB3 VISUALISASI DATA</div>
      <h1 style="font-size:34pt;line-height:1.15;margin:5mm 0 4mm;">Steam Release Atlas<br>Dua Dekade Rilis Game Steam (2006 sampai 2025)</h1>
      <p style="font-size:15pt;color:#B8C6D4;max-width:230mm;margin:0;line-height:1.4;">Dashboard visualisasi data deret waktu interaktif dan beranimasi berbasis Chart.js 4.4.1 dari 114.372 game terpublikasi pada Steam Games Dataset (FronkonGames).</p>
    </div>
    <div class="team">
      <div><strong>Muhammad Haris Azmi</strong><br><span class="mono" style="color:#8C9EB0;">NIM 103012300044</span></div>
      <div><strong>Adika Ghivan Pratama</strong><br><span class="mono" style="color:#8C9EB0;">NIM 103012300212</span></div>
      <div><strong>Raihan Muhammad Althaf Husen</strong><br><span class="mono" style="color:#8C9EB0;">NIM 103012300139</span></div>
      <div><strong>Darrel Saverio</strong><br><span class="mono" style="color:#8C9EB0;">NIM 103012300426</span></div>
    </div>
    <div class="mono" style="font-size:9.5pt;color:#66C0F4;">Demo Live: {LIVE_URL}<br><span style="color:#8C9EB0;">GitHub: {REPO_URL}</span></div>
  </section>

  <section class="slide">
    <div class="slide-top"><span class="kicker">01 / PENDAHULUAN &amp; DATASET</span><span class="num">02 / 08</span></div>
    <h2>Tiga Rezim Kebijakan Steam &amp; Pipeline Data Nyata</h2>
    <div class="body">
      <div class="col" style="flex:1.75;">
        <div class="img-box"><img src="{fig_uri}/fig0_data_pipeline.png" alt="Pipeline data Steam"></div>
        <div class="note"><strong>Pertanyaan Analitis:</strong> Bagaimana pola rilis utama, segmen harga, genre dominan, musiman ganda, serta trade-off Moving Average (NaN) dan akurasi model tren? Kurasi ketat (2006-2012), Greenlight (2012), dan Steam Direct (2017) memicu lonjakan 315x.</div>
      </div>
      <div class="card" style="flex:1;">
        <p><strong style="color:#146294;font-family:Consolas,monospace;font-size:8.5pt;">SUMBER DATA</strong><br>Steam Games Dataset (FronkonGames, MIT)</p>
        <p><strong style="color:#146294;font-family:Consolas,monospace;font-size:8.5pt;">URL MIRROR</strong><br><span class="mono" style="font-size:8.5pt;">huggingface.co/datasets/FronkonGames/steam-games-dataset</span></p>
        <p><strong style="color:#146294;font-family:Consolas,monospace;font-size:8.5pt;">DATA MENTAH</strong><br>124.146 entri unik (0 tanggal gagal parse)</p>
        <p><strong style="color:#146294;font-family:Consolas,monospace;font-size:8.5pt;">PLAYTEST DIHAPUS</strong><br>8.135 entri ($0 dan 0 ulasan)</p>
        <p><strong style="color:#146294;font-family:Consolas,monospace;font-size:8.5pt;">FILTER JENDELA</strong><br>28 pra-2006 &amp; 1.611 parsial 2026 disaring</p>
        <p><strong style="color:#146294;font-family:Consolas,monospace;font-size:8.5pt;">DATA BERSIH</strong><br>114.372 game | 240 bln | 7.305 hari kontinu</p>
        <p><strong style="color:#146294;font-family:Consolas,monospace;font-size:8.5pt;">OUTLIER HARGA</strong><br>309 entri &gt;$100 dibatasi untuk mean/median</p>
      </div>
    </div>
    <div class="foot"><span>Steam Release Atlas | CAK4XBB3 Visualisasi Data | Chart.js 4.4.1 &amp; Vercel</span><span class="mono">n = 114.372 game (2006-2025)</span></div>
  </section>

  <section class="slide">
    <div class="slide-top"><span class="kicker">02 / VISUALISASI CHART.JS 1 &amp; 2</span><span class="num">03 / 08</span></div>
    <h2>Line Plot Bulanan &amp; Stacked Area Segmen Harga</h2>
    <div class="body">
      <div class="col">
        <div class="img-box"><img src="{fig_uri}/dashboard_line_chartjs.png" alt="Chart 1 Line"></div>
        <div class="note"><strong style="color:#146294;">Chart 1: Line Chart (Chart.js)</strong><br>Dari 69 game (2006) melonjak ke 21.713 (2025). Pembersihan Playtest menggeser rekor bulanan ke November 2025 (2.253 game); 2019 turun tipis -2,9% sebelum gelombang pandemi 2020.</div>
      </div>
      <div class="col">
        <div class="img-box"><img src="{fig_uri}/dashboard_area_chartjs.png" alt="Chart 2 Stacked Area"></div>
        <div class="note"><strong style="color:#33691E;">Chart 2: Stacked Area (Chart.js)</strong><br>Gratis ($0) menyumbang 15,8% katalog bersih (18.061 game) dan Ekonomis (&lt;$10) terbesar sejak 2006. Median berbayar hanya $3,49; 56,4% katalog 2006-2025 terbit sejak 2022.</div>
      </div>
    </div>
    <div class="foot"><span>Steam Release Atlas | CAK4XBB3 Visualisasi Data | Chart.js 4.4.1 &amp; Vercel</span><span class="mono">n = 114.372 game (2006-2025)</span></div>
  </section>

  <section class="slide">
    <div class="slide-top"><span class="kicker">02 / VISUALISASI CHART.JS 3 &amp; 4</span><span class="num">04 / 08</span></div>
    <h2>Perbandingan Genre (Multi-Line) &amp; Musiman (Bar + Heatmap)</h2>
    <div class="body">
      <div class="col">
        <div class="img-box"><img src="{fig_uri}/dashboard_multi_chartjs.png" alt="Chart 3 Multi-line"></div>
        <div class="note"><strong style="color:#146294;">Chart 3: Multi-Line Genre (Direct Labeling)</strong><br>Label langsung di ujung kanan menghilangkan kebingungan legenda. Indie memimpin (70,4% katalog; 15.378 pada 2025), diikuti Casual (10.119), lalu Adventure (8.370) sedikit di atas Action (8.024).</div>
      </div>
      <div class="col">
        <div class="img-box"><img src="{fig_uri}/dashboard_seasonal_chartjs.png" alt="Chart 4 Seasonal & Bar"></div>
        <div class="note"><strong style="color:#B03524;">Chart 4: Bar Chart Harian + Overlay &amp; Heatmap</strong><br>Musiman ganda: sejak 2022 puncak tahunan Okt-Nov menjelang Autumn/Winter Sale, dan puncak mingguan Jumat (24,3/hari) serta Kamis (24,2/hari), hampir 5x lipat dibanding akhir pekan (~5/hari).</div>
      </div>
    </div>
    <div class="foot"><span>Steam Release Atlas | CAK4XBB3 Visualisasi Data | Chart.js 4.4.1 &amp; Vercel</span><span class="mono">n = 114.372 game (2006-2025)</span></div>
  </section>

  <section class="slide">
    <div class="slide-top"><span class="kicker">03 / ANALISIS TREN</span><span class="num">05 / 08</span></div>
    <h2>Trade-off Moving Average (NaN) &amp; Perbandingan Model Fitting</h2>
    <div class="body">
      <div class="col" style="flex:1.6;">
        <div class="img-box"><img src="{fig_uri}/dashboard_trend_lab.png" alt="Trend Lab"></div>
      </div>
      <div class="col" style="flex:1;">
        <div class="card">
          <strong style="color:#146294;">Trade-off Window Moving Average</strong>
          <ul>
            <li>Window w menghasilkan w - 1 nilai NaN di awal seri.</li>
            <li>MA-12 bulanan: -8,6% simpangan baku, 11 bln NaN (4,6%).</li>
            <li>MA-24 bulanan (live lab): -16,3% volatilitas, 23 bln NaN (9,6%).</li>
            <li>MA-90 harian: -65,4% volatilitas, 89 hr NaN (8,1%).</li>
          </ul>
        </div>
        <div class="note">
          <strong>Evaluasi Model numpy.polyfit (Bulanan)</strong>
          <ul>
            <li><strong>Polinomial Ordo 3 (Terbaik):</strong> R&sup2; = 0,9694 | RMSE = 93,64</li>
            <li>Polinomial Ordo 2: R&sup2; = 0,9661 | RMSE = 98,56</li>
            <li>Linear (Ordo 1): R&sup2; = 0,8280 | RMSE = 222,10</li>
            <li>Eksponensial: R&sup2; = 0,4753 (overestimate mulai 2022)</li>
          </ul>
        </div>
      </div>
    </div>
    <div class="foot"><span>Polinomial ordo tinggi cocok untuk deskripsi historis 2006-2025, bukan ekstrapolasi jauh ke depan.</span><span class="mono">n = 240 bulan</span></div>
  </section>

  <section class="slide">
    <div class="slide-top"><span class="kicker">04 / INTERAKTIF &amp; ANIMASI</span><span class="num">06 / 08</span></div>
    <h2>Tooltip, Filter, Legend Toggle, Drilldown &amp; Animasi Live</h2>
    <div class="body" style="flex-direction:column;gap:4mm;">
      <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:4mm;flex:1.6;min-height:0;">
        <div class="col"><div class="img-box"><img src="{fig_uri}/dashboard_line_tooltip.png" alt="Tooltip hover"></div><div style="text-align:center;font-size:9pt;color:#146294;font-weight:700;">1. Tooltip Hover Chart.js</div></div>
        <div class="col"><div class="img-box"><img src="{fig_uri}/dashboard_multi_filter_chartjs.png" alt="Filter genre"></div><div style="text-align:center;font-size:9pt;color:#146294;font-weight:700;">2. Filter Chip Genre &amp; Metrik (%)</div></div>
        <div class="col"><div class="img-box"><img src="{fig_uri}/dashboard_drilldown_modal.png" alt="Drilldown modal"></div><div style="text-align:center;font-size:9pt;color:#146294;font-weight:700;">3. Modal Drilldown Heatmap</div></div>
      </div>
      <div class="card" style="display:grid;grid-template-columns:1fr 1fr;gap:6mm;">
        <div><strong>Fitur Interaktif (Minggu 12)</strong><ul><li>Tooltip hover bawaan Chart.js pada seluruh 5 canvas chart.</li><li>Toggle dataset klik legenda (Area Chart &amp; Seasonal Overlay).</li><li>Filter genre, metrik, skala, pencarian 180 game, &amp; mode terang/gelap.</li></ul></div>
        <div><strong>Animasi (Minggu 13)</strong><ul><li>Animasi entrance Chart.js saat halaman dan filter chart dimuat ulang.</li><li>Count-up angka KPI utama dari 0 ke nilai asli saat halaman dibuka.</li><li>Play/Pause linimasa (0.5x-2x), scrubber, &amp; Genre Race 2006-2025.</li></ul></div>
      </div>
    </div>
    <div class="foot"><span>Steam Release Atlas | CAK4XBB3 Visualisasi Data | Chart.js 4.4.1 &amp; Vercel</span><span class="mono">prefers-reduced-motion</span></div>
  </section>

  <section class="slide">
    <div class="slide-top"><span class="kicker">05 / DEPLOYMENT &amp; VERIFIKASI</span><span class="num">07 / 08</span></div>
    <h2>Publikasi Dashboard ke Vercel &amp; Uji Lintas Perangkat</h2>
    <div class="body">
      <div class="img-box" style="flex:1.5;"><img src="{fig_uri}/{live_name}" alt="Tampilan Dashboard Vercel"></div>
      <div class="card" style="flex:1;">
        <strong style="color:#146294;">Langkah Deployment ke Vercel</strong>
        <ul>
          <li>Push source code ke repo GitHub publik (data mentah dikecualikan via <code>.gitignore</code>).</li>
          <li>Konfigurasi <code>vercel.json</code> dan <code>.vercelignore</code> agar hanya aset web (~684 KB data) yang diunggah.</li>
          <li>Impor repo di <strong>vercel.com/new</strong> (Framework: Other, Output: root), lalu Deploy.</li>
          <li>Uji URL aktif dari desktop, tablet, dan HP.</li>
        </ul>
        <hr style="border:none;border-top:0.35mm solid #CAD4DF;margin:4mm 0;">
        <div class="mono" style="font-size:8.6pt;color:#B03524;font-weight:700;">URL AKTIF &amp; REPOSITORY</div>
        <div class="mono" style="font-size:9pt;margin-top:1.5mm;">Live: {LIVE_URL}<br>Repo: {REPO_URL}</div>
        <p style="color:#33691E;font-weight:600;margin-top:4mm;font-size:9pt;">QA Chrome CDP: 5 canvas Chart.js 4.4.1 aktif, 0 error konsol, 0 JS exception, responsif 1440px / 820px / 390px.</p>
      </div>
    </div>
    <div class="foot"><span>Steam Release Atlas | CAK4XBB3 Visualisasi Data | Chart.js 4.4.1 &amp; Vercel</span><span class="mono">WCAG AA</span></div>
  </section>

  <section class="slide">
    <div class="slide-top"><span class="kicker">06 / KESIMPULAN &amp; DEKLARASI AI</span><span class="num">08 / 08</span></div>
    <h2>Enam Insight Utama, Keterbatasan &amp; Transparansi AI</h2>
    <div class="body">
      <div class="card" style="flex:1.45;">
        <strong>Insight Kunci</strong>
        <ul style="font-size:10.5pt;line-height:1.55;">
          <li>Rilis tahunan naik dari <strong>69 (2006)</strong> ke <strong>21.713 (2025)</strong> pasca-Greenlight dan Steam Direct.</li>
          <li>Pembersihan <strong>8.135 Playtest</strong> menggeser puncak bulanan ke <strong>November 2025 (2.253 game)</strong>.</li>
          <li><strong>56,4%</strong> katalog 2006-2025 terbit sejak 2022; game gratis 15,8% &amp; median berbayar <strong>$3,49</strong>.</li>
          <li><strong>Indie</strong> mendominasi (70,4%); Casual (10.119) ke-2 dan Adventure (8.370) sedikit di atas Action (8.024).</li>
          <li>Musiman ganda: puncak tahunan <strong>Okt-Nov</strong> (sejak 2022) dan harian <strong>Kamis-Jumat (~24/hari)</strong> vs akhir pekan (~5/hari).</li>
          <li><strong>Polinomial Ordo 3 (R&sup2; = 0,9694)</strong> unggul atas Linear (0,8280) &amp; Eksponensial (0,4753).</li>
        </ul>
      </div>
      <div class="col" style="flex:1;">
        <div class="note">
          <strong>Kendala &amp; Pengembangan Lanjutan</strong>
          <ul>
            <li>Harga berupa snapshot toko (bukan historis rilis); 309 outlier &gt;$100 dibatasi.</li>
            <li>Selanjutnya: dekomposisi STL/SARIMA dan integrasi pemain aktif historis.</li>
          </ul>
        </div>
        <div class="card" style="border-color:#146294;border-width:0.5mm;flex:1;">
          <strong style="color:#146294;">Deklarasi Penggunaan AI</strong>
          <p style="font-size:9.6pt;">Kelompok menggunakan:</p>
          <ul style="font-size:9.4pt;">
            <li><strong>Google Gemini / Antigravity</strong> (Sedang): preprocessing, Chart.js/Matplotlib, QA CDP, &amp; dokumen.</li>
            <li><strong>Claude</strong> (Rendah): review kesesuaian rubrik <code>Final_Project.pdf</code>.</li>
          </ul>
          <p style="font-size:9.2pt;color:#3F4F5E;">Seluruh interpretasi &amp; kesimpulan adalah pemahaman tim. Screenshot asli percakapan dilampirkan pada <code>Screenshot_AI_103012300044</code>.</p>
        </div>
      </div>
    </div>
    <div class="foot"><span>Steam Release Atlas | CAK4XBB3 Visualisasi Data | Chart.js 4.4.1 &amp; Vercel</span><span class="mono">Presentasi Live (10 mnt)</span></div>
  </section>
</body>
</html>
"""
    html_path = OUT_DIR / "slides_8_deck.html"
    html_path.write_text(html, encoding="utf-8")
    subprocess.run([
        CHROME,
        "--headless=new",
        "--no-pdf-header-footer",
        f"--print-to-pdf={OUT_PDF}",
        html_path.resolve().as_uri(),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"Saved PDF: {OUT_PDF} ({OUT_PDF.stat().st_size:,} bytes)")


def main() -> None:
    build_pptx()
    build_slides_pdf()


if __name__ == "__main__":
    main()
