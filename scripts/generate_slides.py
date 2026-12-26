"""Generate the 10-slide UAS presentation deck (.pptx) matching the Steam Release Atlas theme."""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = ROOT / "figures"
OUT_DIR = ROOT / "slides"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_PPTX = OUT_DIR / "Presentasi_Tugas_Besar_UAS_Visdat.pptx"

PAPER = RGBColor(0xF6, 0xF3, 0xEC)
INSET = RGBColor(0xEF, 0xEA, 0xE0)
PLATE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x17, 0x1C, 0x24)
MUTED = RGBColor(0x4B, 0x55, 0x63)
RULE = RGBColor(0xCF, 0xC8, 0xB8)
SLATE = RGBColor(0x1F, 0x36, 0x4D)
SAGE = RGBColor(0x24, 0x63, 0x63)
OCHRE = RGBColor(0x8F, 0x56, 0x1A)
VERMILION = RGBColor(0xB8, 0x32, 0x22)

SERIF = "Georgia"
SANS = "Segoe UI"
MONO = "Consolas"


def set_bg(slide, color=PAPER):
    bg = slide.background
    fill = bg.fill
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


def add_bullets(slide, x, y, w, h, items, size=12.5, color=INK, space_after=8):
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
    add_rect(slide, 0.55, 0.36, 12.23, 0.02, RULE)
    add_text(slide, 0.55, 0.44, 6.0, 0.25, kicker, size=9.5, color=VERMILION, bold=True, font=MONO)
    add_text(slide, 11.4, 0.44, 1.38, 0.25, f"{slide_num:02d} / 10", size=9.5, color=MUTED, font=MONO, align=PP_ALIGN.RIGHT)
    add_text(slide, 0.55, 0.72, 12.23, 0.6, title, size=24, color=INK, bold=True, font=SERIF)
    add_rect(slide, 0.55, 1.36, 12.23, 0.015, SLATE)
    # Footer bar
    add_rect(slide, 0.55, 7.02, 12.23, 0.015, RULE)
    add_text(slide, 0.55, 7.08, 8.5, 0.26, "Steam Release Atlas  |  CAK4XBB3 Visualisasi Data (UAS)  |  FronkonGames Dataset", size=8.5, color=MUTED, font=SANS)
    add_text(slide, 9.5, 7.08, 3.28, 0.26, "2006 sampai 2025 (n = 114.372)", size=8.5, color=MUTED, font=MONO, align=PP_ALIGN.RIGHT)


def add_image_fit(slide, path: Path, x, y, max_w, max_h):
    from PIL import Image
    with Image.open(path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    fw = iw * ratio
    fh = ih * ratio
    ox = x + (max_w - fw) / 2
    oy = y + (max_h - fh) / 2
    add_rect(slide, ox - 0.05, oy - 0.05, fw + 0.1, fh + 0.1, PLATE, RULE, 0.75)
    slide.shapes.add_picture(str(path), Inches(ox), Inches(oy), width=Inches(fw), height=Inches(fh))


def main() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # SLIDE 1: Cover
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, PAPER)
    add_rect(s1, 0, 0, 0.28, 7.5, SLATE)
    add_rect(s1, 0.28, 0, 0.06, 7.5, VERMILION)
    add_text(s1, 0.85, 1.05, 8.0, 0.35, "TUGAS BESAR AKHIR SEMESTER  |  CAK4XBB3 VISUALISASI DATA", size=11, color=VERMILION, bold=True, font=MONO)
    add_text(s1, 0.85, 1.55, 11.4, 1.55, "Dua Dekade Pertumbuhan\nRilis Game Steam (2006 sampai 2025)", size=38, color=INK, bold=True, font=SERIF, line_spacing=1.14)
    add_text(s1, 0.85, 3.25, 9.8, 0.9, "Analisis deret waktu, pemodelan tren, dan atlas visualisasi interaktif beranimasi berbasis 114.372 entri nyata dari Steam Games Dataset (FronkonGames).", size=17, color=MUTED, line_spacing=1.35)
    add_rect(s1, 0.85, 4.65, 11.6, 0.02, INK)

    members = [
        ("Muhammad Haris Azmi", "103012300044"),
        ("Adika Ghivan Pratama", "103012300212"),
        ("Raihan Muhammad Althaf Husen", "103012300139"),
        ("Darrel Saverio", "103012300426"),
    ]
    for i, (nm, nim) in enumerate(members):
        col_x = 0.85 + (i % 2) * 5.8
        row_y = 4.95 + (i // 2) * 0.8
        add_text(s1, col_x, row_y, 5.2, 0.32, nm, size=14.5, color=INK, bold=True)
        add_text(s1, col_x, row_y + 0.3, 5.2, 0.25, f"NIM {nim}", size=11.5, color=MUTED, font=MONO)

    add_text(s1, 0.85, 6.72, 11.6, 0.3, "Demo Vercel: [ISI_URL_VERCEL_SETELAH_DEPLOY]   |   Sumber: kaggle.com/datasets/fronkongames/steam-games-dataset", size=10, color=MUTED, font=MONO)

    # SLIDE 2: Latar Belakang & Pertanyaan Analitis
    s2 = prs.slides.add_slide(blank)
    add_chrome(s2, 2, "01 / PENDAHULUAN", "Mengapa Ekosistem Rilis Steam Menarik Dianalisis?")
    add_rect(s2, 0.55, 1.65, 5.1, 4.9, INSET, RULE)
    add_text(s2, 0.85, 1.9, 4.5, 0.4, "Tiga Rezim Kebijakan Valve", size=18, color=INK, bold=True, font=SERIF)
    add_bullets(s2, 0.85, 2.48, 4.45, 3.6, [
        "2006 sampai 2012 (Kurasi Ketat): kurang dari 350 game baru per tahun akibat seleksi manual penerbit.",
        "2012 sampai 2017 (Steam Greenlight): komunitas mulai menentukan judul yang masuk, volume melonjak lebih dari 10 kali lipat.",
        "2017 sampai 2025 (Steam Direct): biaya publikasi tetap membuka gerbang rilis independen hingga menembus 21.713 game pada 2025.",
    ], size=13, space_after=14)

    add_text(s2, 6.1, 1.65, 6.6, 0.4, "Lima Pertanyaan Analitis", size=18, color=INK, bold=True, font=SERIF)
    qs = [
        ("Q1", "Bagaimana pola utama rilis game Steam per bulan sepanjang 2006 sampai 2025?"),
        ("Q2", "Bagaimana komposisi segmen harga dan akumulasi katalog berkembang?"),
        ("Q3", "Genre mana yang paling mendorong lonjakan rilis tanpa spaghetti chart?"),
        ("Q4", "Kapan bulan dan hari terpadat untuk merilis game di Steam?"),
        ("Q5", "Bagaimana trade-off window Moving Average (NaN) serta model fitting terbaik?"),
    ]
    for i, (code_q, text_q) in enumerate(qs):
        yy = 2.2 + i * 0.88
        add_rect(s2, 6.1, yy, 0.65, 0.62, SLATE)
        add_text(s2, 6.1, yy + 0.14, 0.65, 0.35, code_q, size=12, color=PLATE, bold=True, font=MONO, align=PP_ALIGN.CENTER)
        add_rect(s2, 6.75, yy, 6.0, 0.62, PLATE, RULE)
        add_text(s2, 6.95, yy + 0.1, 5.65, 0.45, text_q, size=12.2, color=INK)

    # SLIDE 3: Dataset & Pipeline
    s3 = prs.slides.add_slide(blank)
    add_chrome(s3, 3, "02 / DATASET & PEMBERSIHAN", "124.146 Entri Mentah Disaring Menjadi 114.372 Rilis Valid")
    add_image_fit(s3, FIG_DIR / "fig0_data_pipeline.png", 0.55, 1.65, 7.6, 4.15)

    specs = [
        ("Dataset", "Steam Games Dataset (FronkonGames)"),
        ("URL Mirror", "huggingface.co/datasets/FronkonGames/steam-games-dataset"),
        ("Rentang Penuh", "2006-01-01 s.d. 2025-12-31 (20 thn)"),
        ("Granularitas", "7.305 hari | 240 bulan | 20 tahun"),
        ("Playtest Dihapus", "8.135 entri ($0 dan 0 ulasan)"),
        ("Outlier Harga", "309 entri > $100 (cap mean/median)"),
        ("Median Berbayar", "$3,49 USD (mean $5,42 USD)"),
    ]
    add_rect(s3, 8.45, 1.65, 4.33, 5.05, INSET, RULE)
    for i, (k, v) in enumerate(specs):
        yy = 1.88 + i * 0.68
        add_text(s3, 8.7, yy, 3.85, 0.22, k.upper(), size=8.5, color=VERMILION, bold=True, font=MONO)
        add_text(s3, 8.7, yy + 0.2, 3.85, 0.34, v, size=10.8, color=INK, bold=False)
        if i < len(specs) - 1:
            add_rect(s3, 8.7, yy + 0.58, 3.8, 0.01, RULE)

    add_text(s3, 0.55, 6.0, 7.6, 0.72, "Menghapus 8.135 entri Playtest sangat krusial: tanpa filter ini, data 2025 terdistorsi +15% dan puncak bulanan bergeser dari November (2.253 rilis) ke Oktober.", size=11.5, color=MUTED, line_spacing=1.35)

    # SLIDE 4: Line Plot
    s4 = prs.slides.add_slide(blank)
    add_chrome(s4, 4, "03 / VISUALISASI WAJIB 1 (LINE PLOT)", "Laju Rilis Melonjak 315 Kali Lipat dalam Dua Dekade")
    add_image_fit(s4, FIG_DIR / "fig1_line_plot.png", 0.55, 1.55, 9.15, 5.2)
    add_rect(s4, 9.9, 1.65, 2.88, 5.0, INSET, RULE)
    add_text(s4, 10.12, 1.9, 2.45, 0.4, "2.253", size=34, color=VERMILION, bold=True, font=MONO)
    add_text(s4, 10.12, 2.45, 2.45, 0.5, "Puncak rilis satu bulan\n(November 2025)", size=11.5, color=INK, bold=True)
    add_rect(s4, 10.12, 3.08, 2.4, 0.015, RULE)
    add_bullets(s4, 10.12, 3.28, 2.44, 3.2, [
        "2006 hanya mencatat 69 game sepanjang tahun (~6/bulan).",
        "2019 turun tipis -2,9% dibanding 2018 (7.242 vs 7.461).",
        "Rekor harian tertinggi terjadi 23 Okt 2025 (168 game dalam sehari).",
    ], size=11.2, space_after=12)

    # SLIDE 5: Area Plot
    s5 = prs.slides.add_slide(blank)
    add_chrome(s5, 5, "03 / VISUALISASI WAJIB 2 (AREA PLOT)", "56,4% Katalog 2006 sampai 2025 Terbit Sejak 2022")
    add_image_fit(s5, FIG_DIR / "fig2_area_plot.png", 0.55, 1.6, 12.23, 4.3)
    add_rect(s5, 0.55, 6.08, 3.9, 0.78, INSET, RULE)
    add_text(s5, 0.75, 6.2, 3.5, 0.55, "Game Gratis ($0): 18.061 entri (15,8% total katalog bersih).", size=11.2, color=INK)
    add_rect(s5, 4.71, 6.08, 3.9, 0.78, INSET, RULE)
    add_text(s5, 4.91, 6.2, 3.5, 0.55, "Segmen Ekonomis (<$10) menjadi lapisan terbesar setiap tahun pasca-2013.", size=11.2, color=INK)
    add_rect(s5, 8.88, 6.08, 3.9, 0.78, INSET, RULE)
    add_text(s5, 9.08, 6.2, 3.5, 0.55, "Dukungan OS lintas platform: macOS 18,6% dan Linux 13,7%.", size=11.2, color=INK)

    # SLIDE 6: Multiple Time Series
    s6 = prs.slides.add_slide(blank)
    add_chrome(s6, 6, "03 / VISUALISASI WAJIB 3 (MULTIPLE TIME SERIES)", "Direct Labeling Memperjelas Dominasi Indie dan Casual")
    add_image_fit(s6, FIG_DIR / "fig3_multiple_time_series.png", 0.55, 1.55, 9.2, 5.25)
    add_rect(s6, 9.95, 1.65, 2.83, 5.05, INSET, RULE)
    add_text(s6, 10.17, 1.88, 2.45, 0.55, "Mengapa\nDirect Labeling?", size=14, color=INK, bold=True, font=SERIF, line_spacing=1.12)
    add_bullets(s6, 10.17, 2.58, 2.4, 3.85, [
        "Menghilangkan kotak legenda terpisah agar mata langsung membaca garis ke nama genre.",
        "Indie memimpin jauh (70,4% total katalog; 15.378 pada 2025).",
        "Casual menempati peringkat 2 (10.119 pada 2025).",
        "Adventure (8.370) menyalip tipis Action (8.024) di 2025.",
    ], size=11.2, space_after=12)

    # SLIDE 7: Seasonal Plot & Heatmap
    s7 = prs.slides.add_slide(blank)
    add_chrome(s7, 7, "03 / VISUALISASI WAJIB 4 (SEASONAL & HEATMAP)", "Musiman Ganda: Puncak Okt sampai Nov dan Hari Kerja")
    add_image_fit(s7, FIG_DIR / "fig4_seasonal_heatmap.png", 0.55, 1.55, 12.23, 4.45)
    add_text(s7, 0.55, 6.18, 6.0, 0.65, "Pola Tahunan: Oktober dan November konsisten menjadi puncak rilis menjelang Steam Autumn/Winter Sale, lalu melandai di Desember sampai Februari.", size=11.4, color=INK, line_spacing=1.3)
    add_text(s7, 6.8, 6.18, 5.98, 0.65, "Pola Mingguan: Rata-rata rilis Jumat (24,3/hari) dan Kamis (24,2/hari) hampir 5 kali lebih padat dibanding Sabtu (4,9) dan Minggu (5,0).", size=11.4, color=INK, line_spacing=1.3)

    # SLIDE 8: Analisis Tren (MA + Fit)
    s8 = prs.slides.add_slide(blank)
    add_chrome(s8, 8, "04 / ANALISIS TREN (WAJIB)", "Trade-off Moving Average (NaN) dan Perbandingan Fitting")
    add_image_fit(s8, FIG_DIR / "fig5_trend_moving_average.png", 0.55, 1.55, 6.1, 4.4)
    add_image_fit(s8, FIG_DIR / "fig6_trend_fitting.png", 6.85, 1.55, 5.93, 4.4)
    add_rect(s8, 0.55, 6.08, 6.1, 0.78, INSET, RULE)
    add_text(s8, 0.72, 6.18, 5.75, 0.6, "Window w menghilangkan w-1 data awal (NaN). MA-90 harian memangkas simpangan baku -65,4% tetapi memotong 89 hari pertama.", size=10.6, color=INK)
    add_rect(s8, 6.85, 6.08, 5.93, 0.78, INSET, RULE)
    add_text(s8, 7.02, 6.18, 5.6, 0.6, "Poly-3 terbaik (R²=0,9694, RMSE=93,6) | Poly-2 (0,9661) | Linear (0,8280) | Eksponensial gagal menangkap pelandaian (R²=0,4753).", size=10.6, color=INK)

    # SLIDE 9: Web Interaktif & Animasi Vercel
    s9 = prs.slides.add_slide(blank)
    add_chrome(s9, 9, "05 / BONUS INTERAKTIF & ANIMASI (VERCEL)", "Steam Release Atlas: Web Interaktif Beranimasi di Vercel")
    add_rect(s9, 0.55, 1.65, 5.55, 5.1, INSET, RULE)
    add_text(s9, 0.85, 1.88, 5.05, 0.38, "Enam Fitur Interaktif & Animasi", size=17, color=INK, bold=True, font=SERIF)
    add_bullets(s9, 0.85, 2.38, 5.0, 4.05, [
        "Timeline Scrubber & Play/Pause (Plat 01): gambar kurva rilis 2006 sampai 2025 secara kronologis dengan kecepatan 0,5x sampai 2x.",
        "Area Plot Morphing (Plat 02): ganti mode Harga, Kumulatif, dan OS dengan skala absolut atau 100%.",
        "Direct Labeling Dinamis (Plat 03): aktif/nonaktifkan genre, ubah metrik, dan sorot satu garis saat hover.",
        "Heatmap Drilldown (Plat 04): klik sel mana pun untuk membuka modal 8 game nyata terpopuler pada bulan itu.",
        "Live Trend Lab (Plat 05): geser window MA & lihat zona NaN melebar beserta R², RMSE, dan persamaan live.",
        "Genre Race & Explorer (Plat 06): animasi peringkat 2006 sampai 2025 + pencarian 180 game Steam terpopuler.",
    ], size=11.3, space_after=10)

    preview_path = FIG_DIR / "vercel_desktop_preview.png"
    if preview_path.exists():
        add_image_fit(s9, preview_path, 6.35, 1.65, 6.43, 5.1)
    else:
        add_rect(s9, 6.35, 1.65, 6.43, 5.1, PLATE, RULE)
        add_text(s9, 6.8, 3.85, 5.5, 0.8, "[Screenshot pratinjau Vercel akan ditambahkan saat verifikasi]", size=13, color=MUTED, align=PP_ALIGN.CENTER)

    # SLIDE 10: Kesimpulan & Deklarasi AI
    s10 = prs.slides.add_slide(blank)
    add_chrome(s10, 10, "06 / KESIMPULAN & DEKLARASI AI", "Enam Insight Utama, Keterbatasan, dan Transparansi AI")
    add_text(s10, 0.55, 1.62, 6.8, 0.35, "Insight Kunci", size=17, color=INK, bold=True, font=SERIF)
    add_bullets(s10, 0.55, 2.08, 7.0, 4.6, [
        "Rilis tahunan naik dari 69 (2006) ke 21.713 (2025), dipicu transisi Greenlight dan Steam Direct.",
        "Pembersihan 8.135 Playtest ($0, 0 ulasan) mencegah distorsi puncak 2025 dan menggeser rekor ke November 2025.",
        "56,4% katalog 2006 sampai 2025 terbit sejak 2022; segmen gratis 15,8% dan median berbayar $3,49.",
        "Indie mendominasi (70,4%); Casual (10.119) di posisi 2 dan Adventure (8.370) menyalip Action (8.024).",
        "Musiman ganda: puncak tahunan Okt sampai Nov dan puncak mingguan Kamis sampai Jumat.",
        "Model Poly-3 (R²=0,9694) jauh melampaui Linear (0,8280) maupun Eksponensial (0,4753).",
    ], size=12, space_after=11)

    add_rect(s10, 7.85, 1.65, 4.93, 2.25, INSET, RULE)
    add_text(s10, 8.1, 1.85, 4.45, 0.32, "Kendala & Pengembangan", size=15, color=INK, bold=True, font=SERIF)
    add_bullets(s10, 8.1, 2.25, 4.45, 1.5, [
        "Harga bersifat snapshot toko (bukan harga rilis awal); 309 outlier >$100 dibatasi.",
        "Pengembangan lanjutan: dekomposisi STL/SARIMA dan integrasi data pemain aktif historis.",
    ], size=10.8, space_after=8)

    add_rect(s10, 7.85, 4.15, 4.93, 2.55, PLATE, SLATE, 1.2)
    add_text(s10, 8.1, 4.35, 4.45, 0.32, "Deklarasi Penggunaan AI", size=14.5, color=VERMILION, bold=True, font=SERIF)
    add_text(s10, 8.1, 4.75, 4.45, 1.75, "Kelompok menggunakan Google Gemini / Antigravity sebagai alat bantu scripting preprocessing, visualisasi Matplotlib/Plotly/web Vercel, serta penataan laporan. Seluruh interpretasi dan kesimpulan adalah hasil pemahaman tim. Bukti log & panduan screenshot tersedia di Screenshot_AI_103012300044 dan DEKLARASI_AI.md.", size=10.6, color=INK, line_spacing=1.35)

    prs.save(OUT_PPTX)
    print(f"Saved {OUT_PPTX} ({OUT_PPTX.stat().st_size:,} bytes, {len(prs.slides)} slides)")


if __name__ == "__main__":
    main()
