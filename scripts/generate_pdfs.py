"""Generate 5-page Report PDF (matching Final_Project.pdf template) and AI Declaration PDF."""

from __future__ import annotations

import subprocess
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
REPORT_DIR = ROOT / "report"
REPORT_DIR.mkdir(parents=True, exist_ok=True)
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

LIVE_URL = "https://tubes-visdat-iota.vercel.app"
REPO_URL = "https://github.com/azmimharis14/tubes-visdat"


def render_pdf(html_path: Path, pdf_path: Path) -> None:
    cmd = [
        CHROME,
        "--headless=new",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        html_path.resolve().as_uri(),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    reader = PdfReader(str(pdf_path))
    print(f"PDF generated: {pdf_path.name} ({pdf_path.stat().st_size:,} bytes, {len(reader.pages)} pages)")


def build_report_html() -> Path:
    fig_dir = (ROOT / "figures").resolve().as_uri()
    live_shot = ROOT / "figures" / "vercel_live_browser.png"
    deploy_img = live_shot.resolve().as_uri() if live_shot.exists() else f"{fig_dir}/vercel_desktop_preview.png"
    deploy_caption = (
        f"<strong>Gambar 11.</strong> Tampilan live production dashboard pada URL publik <code>{LIVE_URL}</code> (HTTP 200 OK, Chart.js 4.4.1 aktif, diverifikasi via Chrome CDP)."
        if live_shot.exists()
        else f"<strong>Gambar 11.</strong> Tampilan beranda dashboard Steam Release Atlas pada <code>{LIVE_URL}</code>."
    )

    html = f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<title>Laporan Proyek Akhir CAK4XBB3: Steam Release Atlas</title>
<style>
  @page {{ size: A4 portrait; margin: 9.5mm 11mm; }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    font-family: 'Segoe UI', Calibri, Arial, sans-serif;
    color: #171F29;
    background: #FFFFFF;
    font-size: 8.2pt;
    line-height: 1.36;
  }}
  .page {{
    page-break-after: always;
    break-after: page;
    min-height: 274mm;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .page:last-child {{ page-break-after: auto; break-after: auto; }}
  .doc-head {{
    border-bottom: 2px solid #146294;
    padding-bottom: 5pt;
    margin-bottom: 7pt;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    gap: 10pt;
  }}
  .kicker {{
    font-family: Consolas, monospace;
    font-size: 7.2pt;
    color: #146294;
    font-weight: 700;
    letter-spacing: 0.04em;
  }}
  h1 {{
    font-size: 16pt;
    line-height: 1.15;
    margin: 2pt 0 0;
    color: #171F29;
  }}
  h2 {{
    font-size: 11pt;
    margin: 6pt 0 3.5pt;
    padding-bottom: 2pt;
    border-bottom: 1px solid #CAD4DF;
    color: #146294;
  }}
  h3 {{
    font-size: 8.8pt;
    margin: 4.5pt 0 2pt;
    color: #171F29;
  }}
  p {{ margin: 0 0 3.5pt; text-align: justify; }}
  ul, ol {{ margin: 1.5pt 0 4pt 13pt; padding: 0; }}
  li {{ margin-bottom: 1.6pt; }}
  .team-box {{
    background: #F1F4F7;
    border: 1px solid #CAD4DF;
    padding: 5pt 8pt;
    font-size: 7.5pt;
    min-width: 196pt;
  }}
  .team-box div {{ display: flex; justify-content: space-between; gap: 8pt; }}
  .mono {{ font-family: Consolas, monospace; font-size: 7.3pt; }}
  code {{ font-family: Consolas, monospace; font-size: 7.3pt; background: #E6EDF3; padding: 0.5pt 2.5pt; border-radius: 2pt; }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 3.5pt 0 4.5pt;
    font-size: 7.5pt;
  }}
  th, td {{
    border: 1px solid #CAD4DF;
    padding: 2.8pt 4.6pt;
    text-align: left;
  }}
  th {{ background: #F1F4F7; color: #171F29; font-weight: 700; }}
  td.num, th.num {{ text-align: right; font-family: Consolas, monospace; }}
  figure {{
    margin: 3pt 0 4.5pt;
    padding: 3pt;
    border: 1px solid #CAD4DF;
    background: #F1F4F7;
    text-align: center;
  }}
  figure img {{
    max-width: 100%;
    height: auto;
    display: block;
    margin: 0 auto;
    border-radius: 2pt;
  }}
  figcaption {{
    font-size: 7.1pt;
    color: #3F4F5E;
    margin-top: 2pt;
    text-align: left;
  }}
  .note-box {{
    background: #F1F4F7;
    border-left: 3px solid #146294;
    padding: 4pt 7pt;
    margin: 4pt 0;
    font-size: 7.6pt;
  }}
  .page-foot {{
    border-top: 0.8px solid #CAD4DF;
    padding-top: 3pt;
    font-size: 7pt;
    color: #536475;
    display: flex;
    justify-content: space-between;
    font-family: Consolas, monospace;
  }}
  .grid-2 {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6pt;
  }}
</style>
</head>
<body>

<!-- HALAMAN 1: 1. Pendahuluan & 2. Dataset -->
<section class="page">
  <div>
    <div class="doc-head">
      <div>
        <div class="kicker">LAPORAN PROYEK AKHIR | CAK4XBB3 VISUALISASI DATA</div>
        <h1>Steam Release Atlas: Dua Dekade Rilis Game Steam</h1>
        <div style="font-size:8.4pt;color:#3F4F5E;margin-top:2.5pt;">Dashboard Visualisasi Data Interaktif Berbasis Chart.js &amp; Vercel (2006 sampai 2025)</div>
      </div>
      <div class="team-box">
        <div><strong>Muhammad Haris Azmi</strong><span class="mono">103012300044</span></div>
        <div><strong>Adika Ghivan Pratama</strong><span class="mono">103012300212</span></div>
        <div><strong>Raihan M. Althaf Husen</strong><span class="mono">103012300139</span></div>
        <div><strong>Darrel Saverio</strong><span class="mono">103012300426</span></div>
      </div>
    </div>

    <h2>1. Pendahuluan</h2>
    <p>Steam merupakan platform distribusi digital game PC terbesar yang dikelola Valve sejak 2003. Selama dua dekade terakhir, ekosistem penerbitan game di Steam berubah drastis: dari kurasi manual tertutup (2006 sampai 2012), menuju sistem pemungutan suara komunitas <strong>Steam Greenlight</strong> (2012), hingga <strong>Steam Direct</strong> (2017) yang mengganti seleksi manual dengan biaya publikasi tetap.</p>
    <p>Topik ini menarik divisualisasikan karena stempel tanggal rilis merekam dampak kebijakan platform, gelombang pandemi COVID-19 (2020 sampai 2021), serta ledakan pengembang independen. Pertanyaan yang ingin dijawab dari data meliputi:</p>
    <ol>
      <li>Bagaimana pola utama laju rilis game baru Steam per bulan, kuartal, dan tahun dari 2006 sampai 2025?</li>
      <li>Bagaimana komposisi segmen harga (gratis, ekonomis, menengah, premium) dan akumulasi katalog berkembang?</li>
      <li>Genre apa yang mendorong lonjakan rilis dan bagaimana membandingkan trennya secara bersih tanpa <em>spaghetti chart</em>?</li>
      <li>Kapan bulan dan hari terpadat untuk merilis game di Steam?</li>
      <li>Bagaimana trade-off <em>Moving Average</em> (NaN) dan model fitting matematika dalam menangkap tren historis?</li>
    </ol>

    <h2>2. Dataset</h2>
    <table>
      <tr><th style="width:27%;">Atribut</th><th>Keterangan</th></tr>
      <tr><td>Nama Dataset</td><td><strong>Steam Games Dataset</strong> (oleh FronkonGames, lisensi MIT)</td></tr>
      <tr><td>URL Sumber (Kaggle)</td><td class="mono">https://www.kaggle.com/datasets/fronkongames/steam-games-dataset</td></tr>
      <tr><td>URL Mirror Resmi Publik</td><td class="mono">https://huggingface.co/datasets/FronkonGames/steam-games-dataset (parquet)</td></tr>
      <tr><td>Jumlah Baris</td><td>Mentah: <strong>124.146</strong> entri unik &rarr; Bersih: <strong>114.372</strong> game terpublikasi (2006 sampai 2025)</td></tr>
      <tr><td>Granularitas</td><td>20 tahun penuh, 240 bulan, dan 7.305 hari kontinu tanpa celah tanggal</td></tr>
      <tr><td>Variabel Utama</td><td><code>appID, name, release_date, price, genres, windows, mac, linux, positive, negative</code></td></tr>
    </table>

    <figure>
      <img src="{fig_dir}/fig0_data_pipeline.png" style="max-height:70mm;" alt="Pipeline pembersihan data Steam Games Dataset">
      <figcaption><strong>Gambar 1.</strong> Tahapan pembersihan 124.146 entri mentah menjadi 114.372 game terpublikasi (0 tanggal gagal parse) yang diagregasi ke CSV dan JSON untuk dashboard Chart.js.</figcaption>
    </figure>

    <div class="note-box">
      <strong>Temuan Kualitas Data:</strong> Seluruh <strong>8.135 entri Playtest</strong> berharga $0,00 dan memiliki 0 ulasan sehingga bukan rilis komersial. Menyaring Playtest mencegah inflasi +15% pada 2025 dan menggeser puncak bulanan ke <strong>November 2025 (2.253 game)</strong>. Selain itu, 309 entri berharga di atas $100 dibatasi saat menghitung rata-rata dan median harga, lalu 28 entri pra-2006 dan 1.611 entri parsial 2026 disaring agar jendela waktu adil.
    </div>

    <table>
      <tr><th>Ringkasan Katalog Bersih (2006-2025)</th><th class="num">Jumlah</th><th class="num">Pangsa</th><th>Catatan</th></tr>
      <tr><td>Game Berbayar (&gt; $0)</td><td class="num">96.311</td><td class="num">84,2%</td><td>Median $3,49 | Mean $5,42 (cap &le; $100)</td></tr>
      <tr><td>Game Gratis ($0)</td><td class="num">18.061</td><td class="num">15,8%</td><td>Mencakup F2P dan game indie gratis</td></tr>
      <tr><td>Dukungan macOS / Linux</td><td class="num">21.272 / 15.681</td><td class="num">18,6% / 13,7%</td><td>Dihitung dari flag boolean OS</td></tr>
    </table>
  </div>
  <div class="page-foot"><span>Steam Release Atlas | Laporan Proyek Akhir CAK4XBB3</span><span>Halaman 1 dari 5</span></div>
</section>

<!-- HALAMAN 2: 3. Visualisasi (Chart.js 1 & 2) -->
<section class="page">
  <div>
    <h2>3. Visualisasi (Dashboard Chart.js)</h2>
    <p>Empat visualisasi utama di dashboard dibangun menggunakan <strong>Chart.js 4.4.1</strong> yang dimuat melalui CDN dengan <code>defer</code>, dipadukan dengan modul interaktif SVG (heatmap drilldown, trend lab, dan genre race). Berikut tangkapan layar langsung dari dashboard beserta insight tiap chart.</p>

    <h3>3.1 Chart 1 (Line Chart): Laju Rilis Game Baru per Periode (2006 sampai 2025)</h3>
    <figure>
      <img src="{fig_dir}/dashboard_line_chartjs.png" style="max-height:92mm;" alt="Screenshot Chart 1 Line Chart Chart.js pada dashboard">
      <figcaption><strong>Gambar 2.</strong> Tangkapan layar Chart 1 (Line Chart Chart.js) pada mode bulanan dengan penanda tonggak Greenlight (2012), Steam Direct (2017), Pandemi (2020), dan rekor November 2025.</figcaption>
    </figure>
    <p><strong>Insight:</strong> Laju rilis terbagi ke dalam tiga rezim pertumbuhan. Era kurasi manual (2006 sampai 2012) bertahan di bawah 350 game/tahun (hanya 69 game sepanjang 2006). Peluncuran <strong>Steam Greenlight (Agu 2012)</strong> dan <strong>Steam Direct (Jun 2017)</strong> memicu lonjakan ke 7.461 game pada 2018. Setelah jeda tipis pada 2019 (7.242 game, -2,9%), gelombang pandemi 2020 mendorong pertumbuhan hingga <strong>21.713 game pada 2025</strong>, dengan puncak bulanan <strong>2.253 game (November 2025)</strong> dan rekor harian 168 rilis pada 23 Oktober 2025.</p>

    <h3>3.2 Chart 2 (Stacked Area Chart): Struktur Harga &amp; Volume Katalog</h3>
    <figure>
      <img src="{fig_dir}/dashboard_area_chartjs.png" style="max-height:90mm;" alt="Screenshot Chart 2 Stacked Area Chart.js pada dashboard">
      <figcaption><strong>Gambar 3.</strong> Tangkapan layar Chart 2 (Stacked Area Chart.js) menampilkan komposisi segmen harga tahunan, legenda interaktif bawaan Chart.js, serta ringkasan angka 2025 di panel kanan.</figcaption>
    </figure>
    <p><strong>Insight:</strong> Sejak 2006, segmen <strong>Ekonomis (&lt;$10)</strong> selalu mengisi porsi terbesar (71,7% pada 2025, 15.558 game). Game <strong>Gratis ($0)</strong> mencapai 14,4% pada 2025 (3.136 game) dan 15,8% dari total dua dekade. Sebaliknya, segmen <strong>Premium (&gt;$30)</strong> hanya 1,3% pada 2025 (273 game). Pada mode kumulatif, <strong>56,4% dari seluruh 114.372 game 2006 sampai 2025 baru terbit sejak 2022</strong>, memperlihatkan konsentrasi katalog yang sangat miring ke tahun-tahun terbaru.</p>
  </div>
  <div class="page-foot"><span>Steam Release Atlas | Laporan Proyek Akhir CAK4XBB3</span><span>Halaman 2 dari 5</span></div>
</section>

<!-- HALAMAN 3: 3. Visualisasi (Chart.js 3 & 4 + Trend Lab) -->
<section class="page">
  <div>
    <h2>3. Visualisasi (Lanjutan)</h2>

    <h3>3.3 Chart 3 (Multi-Line Chart): Perbandingan Genre dengan Direct Labeling</h3>
    <figure>
      <img src="{fig_dir}/dashboard_multi_chartjs.png" style="max-height:62mm;" alt="Screenshot Chart 3 Multi-line Chart.js pada dashboard">
      <figcaption><strong>Gambar 4.</strong> Tangkapan layar Chart 3 (Multi-Line Chart.js) dengan plugin direct labeling anti-tumpang tindih di sisi kanan, chip filter genre, dan pemilih metrik.</figcaption>
    </figure>
    <p><strong>Insight:</strong> Tag <strong>Indie</strong> memimpin sejak 2013 dan muncul pada 80.552 game (70,4% katalog), mencapai <strong>15.378 rilis pada 2025</strong>. <strong>Casual (10.119)</strong> menempati peringkat kedua sejak 2018, sementara <strong>Adventure (8.370)</strong> sedikit di atas <strong>Action (8.024)</strong> pada 2025. <strong>Simulation (5.275)</strong> tumbuh stabil. Penempatan label langsung di ujung kanan menghindari kotak legenda terpisah pada layar desktop (dan otomatis beralih ke legenda Chart.js pada layar HP &lt; 680px).</p>

    <h3>3.4 Chart 4 (Bar Chart &amp; Overlay Musiman Chart.js + Heatmap SVG)</h3>
    <figure>
      <img src="{fig_dir}/dashboard_seasonal_chartjs.png" style="max-height:62mm;" alt="Screenshot Chart 4 Bar Chart, Overlay Musiman Chart.js, dan Heatmap">
      <figcaption><strong>Gambar 5.</strong> Bagian 04 dashboard: Heatmap kepadatan rilis SVG (kiri), Overlay Musiman 2021-2025 Chart.js (kanan atas), dan Bar Chart rata-rata rilis per hari Chart.js (kanan bawah).</figcaption>
    </figure>
    <p><strong>Insight:</strong> Data memperlihatkan musiman ganda. Secara <strong>tahunan</strong>, sejak 2022 dua bulan terpadat konsisten <strong>Oktober dan November</strong>, menjelang musim diskon <em>Autumn</em> dan <em>Winter Sale</em>. Pada rata-rata 2021 sampai 2025, rilis sedikit turun pada Desember dan paling rendah pada Januari dan Februari. Secara <strong>mingguan</strong>, Bar Chart menunjukkan rilis terkonsentrasi pada <strong>Jumat (24,31 game/hari)</strong> dan <strong>Kamis (24,19 game/hari)</strong>, sekitar <strong>4,9 kali lebih padat</strong> dibanding Sabtu (4,94) dan Minggu (5,00).</p>

    <h3>3.5 Modul Tambahan: Laboratorium Analisis Tren (Moving Average &amp; Fitting)</h3>
    <figure>
      <img src="{fig_dir}/dashboard_trend_lab.png" style="max-height:52mm;" alt="Screenshot Trend Lab Moving Average dan Fitting">
      <figcaption><strong>Gambar 6.</strong> Trend Lab menghitung ulang zona NaN, simpangan baku, R&sup2;, RMSE, MAE, dan persamaan polinomial langsung di browser (contoh: MA-24 memotong 23 bulan awal menjadi NaN).</figcaption>
    </figure>
  </div>
  <div class="page-foot"><span>Steam Release Atlas | Laporan Proyek Akhir CAK4XBB3</span><span>Halaman 3 dari 5</span></div>
</section>

<!-- HALAMAN 4: 4. Interaktif & Animasi -->
<section class="page">
  <div>
    <h2>4. Interaktif &amp; Animasi</h2>
    <p>Seluruh interaksi dan animasi dibangun sesuai kebutuhan materi visualisasi interaktif dan animasi, lalu diuji menggunakan Chrome DevTools Protocol (0 error konsol dan 0 exception JavaScript).</p>

    <div class="grid-2">
      <figure>
        <img src="{fig_dir}/dashboard_line_tooltip.png" style="max-height:64mm;" alt="Screenshot tooltip hover Chart.js">
        <figcaption><strong>Gambar 7. Tooltip Hover Chart.js.</strong> Mengarahkan kursor pada Chart 1 menampilkan periode, jumlah rilis baru, dan total kumulatif (contoh: <code>2024-01</code>, 1.181 rilis baru, 75.766 kumulatif).</figcaption>
      </figure>
      <figure>
        <img src="{fig_dir}/dashboard_multi_filter_chartjs.png" style="max-height:64mm;" alt="Screenshot filter genre dan metrik">
        <figcaption><strong>Gambar 8. Filter Genre &amp; Metrik.</strong> Chip <code>RPG</code> diaktifkan dan metrik diubah ke <em>Pangsa dari total (%)</em>; direct label ikut menghitung ulang secara otomatis.</figcaption>
      </figure>
    </div>

    <div class="grid-2">
      <figure>
        <img src="{fig_dir}/dashboard_line_anim_mid.png" style="max-height:64mm;" alt="Screenshot animasi linimasa di tengah pemutaran">
        <figcaption><strong>Gambar 9. Animasi Pemutaran Linimasa.</strong> Saat tombol <em>Putar</em> ditekan atau scrubber digeser (posisi <code>2017-08</code>, 591 rilis), garis kurva dan tonggak sejarah muncul bertahap.</figcaption>
      </figure>
      <figure>
        <img src="{fig_dir}/dashboard_drilldown_modal.png" style="max-height:64mm;" alt="Screenshot modal drilldown heatmap">
        <figcaption><strong>Gambar 10. Modal Drilldown Heatmap.</strong> Mengklik sel <em>November 2025</em> membuka dialog berisi 8 game nyata teratas dengan sampul resmi, harga, ulasan, dan tautan Steam Store.</figcaption>
      </figure>
    </div>

    <table>
      <tr><th style="width:24%;">Kategori</th><th style="width:32%;">Fitur</th><th>Cara Kerja &amp; Bukti Verifikasi</th></tr>
      <tr><td>Interaktif (Minggu 12)</td><td>Tooltip Hover (Chart.js)</td><td>Aktif otomatis di seluruh 5 canvas chart dan modul SVG tambahan.</td></tr>
      <tr><td>Interaktif (Minggu 12)</td><td>Legend Toggle (Chart.js)</td><td>Klik legenda pada Area Chart (Harga/OS) dan Overlay Musiman menyembunyikan/menampilkan seri.</td></tr>
      <tr><td>Interaktif (Minggu 12)</td><td>Filter &amp; Pencarian</td><td>Granularitas waktu, skala absolut/100%, chip genre, metrik, dan pencarian 180 game (disertai empty state).</td></tr>
      <tr><td>Interaktif (Minggu 12)</td><td>Tema, Keyboard &amp; Modal</td><td>Toggle gelap/terang, navigasi <code>Tab/Enter/Escape</code>, fokus jelas, dan modal drilldown native <code>&lt;dialog&gt;</code>.</td></tr>
      <tr><td>Animasi (Minggu 13)</td><td>Entrance Chart.js</td><td>Animasi <code>easeOutQuart</code> saat halaman dan pergantian filter/mode chart dimuat ulang.</td></tr>
      <tr><td>Animasi (Minggu 13)</td><td>Count-up KPI Hero</td><td>Angka KPI utama naik halus dari 0 ke nilai asli saat halaman dibuka (114.372; 21.713; 2.253; $3,49).</td></tr>
      <tr><td>Animasi (Minggu 13)</td><td>Timeline &amp; Genre Race</td><td>Putar/Jeda (0.5x sampai 2x) pada Chart 1, sorot tahun heatmap, serta animasi peringkat genre 2006-2025.</td></tr>
      <tr><td>Aksesibilitas</td><td>Reduced Motion</td><td>Seluruh animasi menghormati preferensi sistem <code>prefers-reduced-motion: reduce</code>.</td></tr>
    </table>
  </div>
  <div class="page-foot"><span>Steam Release Atlas | Laporan Proyek Akhir CAK4XBB3</span><span>Halaman 4 dari 5</span></div>
</section>

<!-- HALAMAN 5: 5. Deployment & 6. Kesimpulan -->
<section class="page">
  <div>
    <h2>5. Deployment</h2>
    <table>
      <tr><th style="width:26%;">Komponen</th><th>Keterangan</th></tr>
      <tr><td>Platform Hosting</td><td><strong>Vercel</strong> (Static Frontend, free tier, konfigurasi <code>vercel.json</code> &amp; <code>.vercelignore</code>)</td></tr>
      <tr><td>URL Live Dashboard</td><td class="mono">{LIVE_URL}</td></tr>
      <tr><td>Repository GitHub (Publik)</td><td class="mono">{REPO_URL}</td></tr>
      <tr><td>Pengujian Lintas Perangkat</td><td>Desktop 1440px, Tablet 820px, dan Mobile 390px (0 overflow, tombol &ge; 44px, input &ge; 16px)</td></tr>
    </table>

    <p><strong>Langkah-langkah Deployment:</strong></p>
    <ol>
      <li>Menyiapkan file statis di root repository (<code>index.html</code>, <code>style.css</code>, <code>app.js</code>, folder <code>data/*.json</code>, <code>vercel.json</code>) dan mengecualikan file mentah/besar melalui <code>.gitignore</code> serta <code>.vercelignore</code> agar payload ringan.</li>
      <li>Melakukan <code>git commit</code> dan <code>git push</code> ke repository GitHub publik (<code>azmimharis14/tubes-visdat</code>), lalu memastikan status repository publik dapat dibuka dari jendela incognito.</li>
      <li>Membuka dashboard <strong>Vercel</strong> (<code>vercel.com/new</code>), mengimpor repository GitHub tersebut dengan <em>Framework Preset</em> <code>Other</code> dan <em>Output Directory</em> kosong (root), lalu menekan tombol <strong>Deploy</strong>.</li>
      <li>Membuka URL publik hasil deployment pada browser laptop dan ponsel untuk memverifikasi Chart.js CDN, tooltip, animasi, dan gambar sampul game berjalan tanpa error.</li>
    </ol>

    <figure>
      <img src="{deploy_img}" style="max-height:74mm;" alt="Screenshot deployment dashboard Steam Release Atlas">
      <figcaption>{deploy_caption}</figcaption>
    </figure>

    <h2>6. Kesimpulan</h2>
    <h3>Hal yang Berhasil Dicapai</h3>
    <ol>
      <li><strong>Pertumbuhan tiga rezim:</strong> Rilis tahunan meningkat dari <strong>69 game (2006)</strong> menjadi <strong>21.713 game (2025)</strong> seiring pergeseran dari kurasi manual ke Greenlight (2012) dan Steam Direct (2017).</li>
      <li><strong>Dampak pembersihan data nyata:</strong> Menyaring <strong>8.135 entri Playtest</strong> ($0 dan 0 ulasan) mencegah bias 2025 dan menggeser puncak bulanan ke <strong>November 2025 (2.253 game)</strong>.</li>
      <li><strong>Struktur katalog modern:</strong> Sebanyak <strong>56,4% katalog</strong> rilis sejak 2022; game gratis 15,8% dan median berbayar hanya <strong>$3,49 USD</strong>.</li>
      <li><strong>Dominasi genre &amp; musiman ganda:</strong> Indie mengisi 70,4% katalog; Casual (10.119) ke-2, Adventure (8.370) sedikit di atas Action (8.024). Sejak 2022 puncak tahunan terjadi Okt-Nov, dan puncak harian Kamis-Jumat (~24/hari vs ~5/hari akhir pekan).</li>
      <li><strong>Pemodelan tren &amp; implementasi web:</strong> Polinomial Ordo 3 (R&sup2; = 0,9694; RMSE = 93,64) melampaui Linear (0,8280) dan Eksponensial (0,4753). Keempat chart utama berhasil diimplementasikan dengan <strong>Chart.js 4.4.1</strong>, interaktif, beranimasi, dan bebas error di Chrome CDP.</li>
    </ol>

    <h3>Kendala yang Dihadapi &amp; Pengembangan Selanjutnya</h3>
    <p>Kendala utama meliputi sifat kolom harga sebagai snapshot toko (bukan harga rilis awal), adanya 309 outlier harga di atas $100, serta data tahun 2026 yang belum lengkap. Di tahap revisi, tantangan teknis muncul saat memigrasikan direct labeling ke Chart.js 4 karena Proxy scriptable option membungkus fungsi formatter di dalam konfigurasi plugin; masalah tersebut terselesaikan dengan memindahkan logika format ke dalam badan plugin. Jika waktu lebih panjang tersedia, dashboard dapat dikembangkan dengan dekomposisi formal <strong>STL/SARIMA</strong> serta integrasi data pemain aktif historis untuk menganalisis sisi permintaan pasar.</p>

    <div class="note-box">
      <strong>Deklarasi Singkat Penggunaan AI:</strong> Kelompok menggunakan <strong>Google Gemini / Antigravity</strong> (preprocessing, visualisasi Chart.js/Matplotlib, QA CDP, dokumen) dan <strong>Claude</strong> (review rubrik <code>Final_Project.pdf</code>, audit klaim terhadap data, dan revisi dokumen). Seluruh interpretasi dan kesimpulan adalah hasil pemahaman tim sendiri. Rincian lengkap dan petunjuk lampiran screenshot asli tersedia di <code>docs/DEKLARASI_AI.md</code>, <code>report/Deklarasi_Penggunaan_AI.pdf</code>, dan notebook.
    </div>
  </div>
  <div class="page-foot"><span>Steam Release Atlas | Laporan Proyek Akhir CAK4XBB3</span><span>Halaman 5 dari 5</span></div>
</section>
</body>
</html>
"""
    out_html = REPORT_DIR / "laporan_uas_steam.html"
    out_html.write_text(html, encoding="utf-8")
    return out_html


def build_ai_decl_html() -> Path:
    html = """<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<title>Lembar Deklarasi Penggunaan AI: Steam Release Atlas</title>
<style>
  @page { size: A4 portrait; margin: 13mm 14mm; }
  body { font-family: 'Segoe UI', Calibri, Arial, sans-serif; color: #171F29; font-size: 9pt; line-height: 1.44; margin: 0; }
  h1 { font-size: 15.5pt; margin: 0 0 5pt; color: #111827; font-weight: 700; }
  p { margin: 0 0 8pt; }
  blockquote {
    border-left: 3.5px solid #16445C;
    margin: 8pt 0 12pt;
    padding: 4pt 0 4pt 12pt;
    font-style: italic;
    color: #171F29;
    font-size: 9.4pt;
  }
  table { width: 100%; border-collapse: collapse; margin: 6pt 0 10pt; font-size: 8.6pt; }
  th, td { border: 1px solid #9AA8B5; padding: 5.5pt 7pt; text-align: left; vertical-align: top; }
  th { background: #16445C; color: #FFFFFF; font-weight: 700; border-color: #16445C; }
  tbody tr:nth-child(even) td { background: #EEF3F6; }
  td.num { text-align: center; width: 6%; }
  code { font-family: Consolas, monospace; font-size: 8.4pt; background: #E6EDF3; padding: 0.5pt 2.5pt; border-radius: 2pt; }
  .note { font-size: 8.6pt; color: #3F4F5E; border-top: 1px solid #CAD4DF; padding-top: 8pt; margin-top: 10pt; }
</style>
</head>
<body>
  <h1>Lembar Deklarasi Penggunaan AI</h1>
  <p>Tugas Besar Proyek Akhir CAK4XBB3 Visualisasi Data &middot; <strong>Steam Release Atlas</strong> (disertakan pula pada sel markdown notebook sebelum Daftar Pustaka).</p>

  <blockquote>
    &ldquo;Saya, <strong>Muhammad Haris Azmi / 103012300044</strong>, bersama anggota kelompok <strong>Adika Ghivan Pratama / 103012300212</strong>, <strong>Raihan Muhammad Althaf Husen / 103012300139</strong>, dan <strong>Darrel Saverio / 103012300426</strong>, menyatakan bahwa saya/kami <strong>menggunakan</strong> alat AI generatif dalam pengerjaan tugas ini. Seluruh interpretasi, insight, dan kesimpulan yang disampaikan merupakan hasil pemahaman saya/kami sendiri.&rdquo;
  </blockquote>

  <table>
    <thead>
      <tr>
        <th class="num">No</th>
        <th style="width:20%;">Nama Tools AI</th>
        <th style="width:20%;">Bagian yang Dibantu</th>
        <th>Bentuk Bantuan / Tujuan Prompt</th>
        <th style="width:15%;">Tingkat Ketergantungan</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td class="num">1</td>
        <td>Google Gemini</td>
        <td>Eksplorasi &amp; Preprocessing Data</td>
        <td>Membantu menulis skrip Python pembersihan <code>steam_games.parquet</code> (124.146 entri), identifikasi 8.135 entri Playtest, pembatasan 309 outlier harga &gt;$100, serta agregasi CSV/JSON.</td>
        <td>Sedang</td>
      </tr>
      <tr>
        <td class="num">2</td>
        <td>Google Gemini</td>
        <td>Visualisasi Matplotlib, Seaborn, Plotly &amp; Animasi</td>
        <td>Membantu merancang sintaks direct labeling tanpa tumpang tindih, zona NaN <code>axvspan</code>, perbandingan <code>numpy.polyfit</code>, dan animasi <code>FuncAnimation</code> di notebook.</td>
        <td>Sedang</td>
      </tr>
      <tr>
        <td class="num">3</td>
        <td>Google Gemini / Antigravity</td>
        <td>Migrasi Chart.js, QA &amp; Dokumen Akhir</td>
        <td>Membantu memigrasikan 4 chart utama (+ seasonal overlay) ke Chart.js 4.4.1, verifikasi Chrome CDP, menyusun laporan 5 halaman, slide 8 halaman, dan naskah presentasi live.</td>
        <td>Sedang</td>
      </tr>
      <tr>
        <td class="num">4</td>
        <td>Google Gemini<br><span style="font-size:7.6pt;">share.gemini.google/MmBu1yACt0wS</span></td>
        <td>Validasi Statistik &amp; Pemahaman Kode</td>
        <td>Memvalidasi alasan pembersihan Playtest/outlier, menjelaskan <code>options.interaction</code>, <code>legend</code>, bug Proxy <code>TypeError</code> Chart.js 4, serta trade-off NaN MA dan risiko ekstrapolasi Poly-3.</td>
        <td>Rendah</td>
      </tr>
      <tr>
        <td class="num">5</td>
        <td>Claude</td>
        <td>Review Kesesuaian Rubrik &amp; Revisi</td>
        <td>Membantu mengaudit kesesuaian proyek terhadap <code>Final_Project.pdf</code> dan menyusun daftar perbaikan <code>REVISI_UAS_Visdat.md</code>.</td>
        <td>Rendah</td>
      </tr>
      <tr>
        <td class="num">6</td>
        <td>Claude (Claude Code)</td>
        <td>Audit Akhir &amp; Revisi Dokumen</td>
        <td>Membantu mencocokkan klaim laporan, slide, notebook, dan naskah dengan data, lalu merevisi kalimat yang keliru, tampilan dashboard di HP, dan tata letak slide.</td>
        <td>Sedang</td>
      </tr>
    </tbody>
  </table>

  <p class="note"><strong>Lampiran Screenshot Prompting (Opsi b, Bagian 7 <code>Final_Project.pdf</code>):</strong> Dikumpulkan terpisah pada berkas <code>report/Screenshot_AI_103012300044.pdf</code> (memuat 6 halaman tangkapan layar resolusi tinggi sesi <strong>Google Gemini</strong> <code>https://share.gemini.google/MmBu1yACt0wS</code> dan 1 halaman tangkapan layar asli sesi <strong>Claude</strong>). Seluruh tangkapan layar menampilkan platform, prompt, dan respons asli.</p>
</body>
</html>
"""
    out_html = REPORT_DIR / "deklarasi_ai.html"
    out_html.write_text(html, encoding="utf-8")
    return out_html


def build_screenshot_ai_html() -> Path:
    shot_dir = (ROOT / "docs" / "ai_screenshots").resolve().as_uri()
    gemini_pages = [
        ("gemini_hd_1.png", "Halaman 1/6", "Validasi statistik pembersihan dataset Steam (bagian tabel awal & prompt)"),
        ("gemini_hd_2.png", "Halaman 2/6", "Lanjutan tabel pembersihan data & dampak 8.135 Playtest terhadap harga/puncak"),
        ("gemini_hd_3.png", "Halaman 3/6", "Prompt Chart.js 4.4.1, options.interaction, dan awal plugins.legend"),
        ("gemini_hd_4.png", "Halaman 4/6", "Penjelasan plugins.legend & bug Proxy TypeError pada Chart.js 4"),
        ("gemini_hd_5.png", "Halaman 5/6", "Solusi Chart.js 4, prompt deret waktu, & alasan w - 1 nilai NaN Moving Average"),
        ("gemini_hd_6.png", "Halaman 6/6", "Kelemahan model Eksponensial pasca-2020 & risiko ekstrapolasi Polinomial Ordo 3"),
    ]
    gem_sections = []
    for idx, (fname, label, cap) in enumerate(gemini_pages, start=2):
        gem_sections.append(f"""
  <section class="page">
    <div>
      <div class="head">
        <div class="kicker">BUKTI GOOGLE GEMINI ({label}) | HTTPS://SHARE.GEMINI.GOOGLE/MMBU1YACT0WS</div>
        <h2 style="margin:2pt 0 0;border:none;">{cap}</h2>
      </div>
      <div class="shot-wrap"><img src="{shot_dir}/{fname}" alt="Screenshot resolusi tinggi Google Gemini {label}"></div>
    </div>
    <div class="foot"><span>Screenshot_AI_103012300044 | Google Gemini (Resolusi Tinggi)</span><span>Halaman {idx} dari 8</span></div>
  </section>""")
    gem_html = "\n".join(gem_sections)

    html = f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<title>Screenshot_AI_103012300044: Lampiran Bukti Percakapan AI</title>
<style>
  @page {{ size: A4 portrait; margin: 8mm 10mm; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: 'Segoe UI', Calibri, Arial, sans-serif; color: #171F29; font-size: 8.8pt; line-height: 1.4; background: #FFFFFF; }}
  .page {{ page-break-after: always; break-after: page; display: flex; flex-direction: column; justify-content: space-between; min-height: 279mm; }}
  .page:last-child {{ page-break-after: auto; break-after: auto; }}
  .head {{ border-bottom: 1.6px solid #16445C; padding-bottom: 4pt; margin-bottom: 6pt; }}
  .kicker {{ font-family: Consolas, monospace; font-size: 7.2pt; color: #16445C; font-weight: 700; }}
  h1 {{ font-size: 16pt; margin: 2pt 0 2pt; color: #111827; }}
  h2 {{ font-size: 10pt; color: #16445C; margin: 6pt 0 4pt; border-bottom: 1px solid #CAD4DF; padding-bottom: 2pt; }}
  table {{ width: 100%; border-collapse: collapse; margin: 6pt 0 10pt; font-size: 8.4pt; }}
  th, td {{ border: 1px solid #9AA8B5; padding: 5.5pt 7pt; text-align: left; vertical-align: top; }}
  th {{ background: #16445C; color: #FFFFFF; font-weight: 700; border-color: #16445C; }}
  tbody tr:nth-child(even) td {{ background: #EEF3F6; }}
  .meta-box {{ background: #EEF3F6; border-left: 3.5px solid #16445C; padding: 7pt 10pt; margin: 8pt 0; font-size: 8.4pt; }}
  .shot-wrap {{ display: flex; align-items: center; justify-content: center; border: 1px solid #CAD4DF; background: #131314; padding: 2mm; margin: 2pt 0; }}
  .shot-wrap img {{ width: 100%; max-height: 252mm; object-fit: contain; display: block; }}
  .shot-wrap-wide img {{ width: 100%; max-height: 220mm; object-fit: contain; display: block; }}
  .cap {{ font-size: 8pt; color: #3F4F5E; margin-top: 5pt; }}
  .foot {{ border-top: 0.8px solid #CAD4DF; padding-top: 3pt; font-size: 7.2pt; color: #536475; display: flex; justify-content: space-between; font-family: Consolas, monospace; }}
  code {{ font-family: Consolas, monospace; font-size: 7.8pt; background: #E6EDF3; padding: 0.5pt 2.5pt; }}
</style>
</head>
<body>
  <section class="page">
    <div>
      <div class="head">
        <div class="kicker">LAMPIRAN BUKTI PENGGUNAAN AI | BAGIAN 7 FINAL_PROJECT.PDF (OPSI B)</div>
        <h1>Screenshot_AI_103012300044</h1>
        <div style="font-size:8.8pt;color:#3F4F5E;">Kelompok Steam Release Atlas | CAK4XBB3 Visualisasi Data</div>
      </div>

      <h2>Anggota Kelompok</h2>
      <table>
        <thead><tr><th style="width:10%;">No</th><th>Nama Lengkap</th><th style="width:26%;">NIM</th></tr></thead>
        <tbody>
          <tr><td>1</td><td>Muhammad Haris Azmi</td><td style="font-family:Consolas,monospace;">103012300044</td></tr>
          <tr><td>2</td><td>Adika Ghivan Pratama</td><td style="font-family:Consolas,monospace;">103012300212</td></tr>
          <tr><td>3</td><td>Raihan Muhammad Althaf Husen</td><td style="font-family:Consolas,monospace;">103012300139</td></tr>
          <tr><td>4</td><td>Darrel Saverio</td><td style="font-family:Consolas,monospace;">103012300426</td></tr>
        </tbody>
      </table>

      <h2>Daftar Bukti Tangkapan Layar Percakapan AI</h2>
      <table>
        <thead><tr><th style="width:8%;">No</th><th style="width:26%;">Platform AI</th><th style="width:36%;">Topik / Isi Bukti</th><th>Halaman</th></tr></thead>
        <tbody>
          <tr><td>1</td><td>Google Gemini<br><span style="font-size:7.4pt;">share.gemini.google/MmBu1yACt0wS</span></td><td>Validasi statistik pembersihan dataset (8.135 Playtest &amp; 309 outlier), teknis Chart.js 4.4.1 (<code>interaction</code>, <code>legend</code>, Proxy <code>TypeError</code>), serta Moving Average NaN &amp; risiko ekstrapolasi Poly-3 (resolusi tinggi, 6 bagian)</td><td><strong>Hal. 2 sampai 7</strong></td></tr>
          <tr><td>2</td><td>Claude<br><span style="font-size:7.4pt;">claude.ai (Free plan)</span></td><td>Audit kesesuaian proyek terhadap <code>Final_Project.pdf</code> dan penyusunan daftar perbaikan <code>REVISI_UAS_Visdat.md</code> (resolusi asli 1637&times;827)</td><td><strong>Hal. 8</strong></td></tr>
        </tbody>
      </table>

      <div class="meta-box">
        <strong>Catatan Kualitas &amp; Keaslian Gambar:</strong> Tangkapan layar Google Gemini pada Halaman 2 sampai 7 diambil ulang langsung dari tautan berbagi publik resmi <code>https://share.gemini.google/MmBu1yACt0wS</code> pada resolusi tinggi (1696&times;2336 px) sehingga seluruh teks, tabel, rumus, blok kode, dan header platform <strong>Gemini</strong> terbaca jelas. Tangkapan layar <strong>Claude</strong> pada Halaman 8 memakai gambar asli unggahan pengguna (1637&times;827 px). Untuk transparansi penuh, sesi Google Gemini / Antigravity saat pengerjaan kode &amp; QA juga tetap dicantumkan pada tabel <em>Lembar Deklarasi Penggunaan AI</em>.
      </div>
    </div>
    <div class="foot"><span>Screenshot_AI_103012300044 | Steam Release Atlas</span><span>Halaman 1 dari 8</span></div>
  </section>
{gem_html}
  <section class="page">
    <div>
      <div class="head">
        <div class="kicker">BUKTI CLAUDE (1/1) | PLATFORM: CLAUDE (FREE PLAN)</div>
        <h2 style="margin:2pt 0 0;border:none;">Audit Rubrik Final_Project.pdf &amp; Penyusunan REVISI_UAS_Visdat.md</h2>
      </div>
      <div class="shot-wrap shot-wrap-wide"><img src="{shot_dir}/claude_review_hd.png" alt="Screenshot asli Claude audit rubrik dan daftar revisi"></div>
      <div class="cap"><strong>Gambar B1.</strong> Tangkapan layar asli percakapan di <strong>Claude</strong> (<em>Revisi dokumen markdown</em>) yang mengaudit arsip proyek terhadap <code>Final_Project.pdf</code> dan menghasilkan berkas <code>REVISI_UAS_Visdat.md</code>: kewajiban Chart.js, URL Vercel, batas 8 slide, langkah deployment di laporan, dan perbaikan deklarasi AI.</div>
    </div>
    <div class="foot"><span>Screenshot_AI_103012300044 | Claude</span><span>Halaman 8 dari 8</span></div>
  </section>
</body>
</html>
"""
    out_html = REPORT_DIR / "screenshot_ai.html"
    out_html.write_text(html, encoding="utf-8")
    return out_html


def main() -> None:
    report_html = build_report_html()
    ai_html = build_ai_decl_html()
    ss_ai_html = build_screenshot_ai_html()
    render_pdf(report_html, REPORT_DIR / "Laporan_Tugas_Besar_UAS_Visdat.pdf")
    render_pdf(ai_html, REPORT_DIR / "Deklarasi_Penggunaan_AI.pdf")
    render_pdf(ss_ai_html, REPORT_DIR / "Screenshot_AI_103012300044.pdf")


if __name__ == "__main__":
    main()
