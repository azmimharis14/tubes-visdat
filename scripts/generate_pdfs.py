"""Generate 5-page Report PDF and standalone AI Declaration PDF via Chrome headless."""

from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORT_DIR = ROOT / "report"
REPORT_DIR.mkdir(parents=True, exist_ok=True)
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


def render_pdf(html_path: Path, pdf_path: Path) -> None:
    cmd = [
        CHROME,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        html_path.resolve().as_uri(),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"PDF generated: {pdf_path} ({pdf_path.stat().st_size:,} bytes)")


def build_report_html() -> Path:
    fig_dir = (ROOT / "figures").resolve().as_uri()
    html = f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<title>Laporan Tugas Besar UAS Visualisasi Data: Steam Release Atlas</title>
<style>
  @page {{ size: A4 portrait; margin: 9.5mm 11mm; }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    font-family: 'Segoe UI', Calibri, Arial, sans-serif;
    color: #171C24;
    background: #FFFFFF;
    font-size: 8.25pt;
    line-height: 1.35;
  }}
  .page {{
    page-break-after: always;
    break-after: page;
    min-height: 270mm;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .page:last-child {{ page-break-after: auto; break-after: auto; }}
  .doc-head {{
    border-bottom: 2px solid #171C24;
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
    color: #B83222;
    font-weight: 700;
    letter-spacing: 0.04em;
  }}
  h1 {{
    font-family: Georgia, Cambria, serif;
    font-size: 16pt;
    line-height: 1.15;
    margin: 2pt 0 0;
    color: #171C24;
  }}
  h2 {{
    font-family: Georgia, Cambria, serif;
    font-size: 11.2pt;
    margin: 7pt 0 3.5pt;
    padding-bottom: 2pt;
    border-bottom: 1px solid #CFC8B8;
    color: #1F364D;
  }}
  h3 {{
    font-size: 8.9pt;
    margin: 4.5pt 0 2pt;
    color: #171C24;
  }}
  p {{ margin: 0 0 3.8pt; text-align: justify; }}
  ul, ol {{ margin: 1.5pt 0 4.5pt 13pt; padding: 0; }}
  li {{ margin-bottom: 1.8pt; }}
  .team-box {{
    background: #F6F3EC;
    border: 1px solid #CFC8B8;
    padding: 5pt 8pt;
    font-size: 7.6pt;
    min-width: 196pt;
  }}
  .team-box div {{ display: flex; justify-content: space-between; gap: 8pt; }}
  .mono {{ font-family: Consolas, monospace; font-size: 7.5pt; }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 3.5pt 0 5pt;
    font-size: 7.6pt;
  }}
  th, td {{
    border: 1px solid #CFC8B8;
    padding: 2.8pt 4.8pt;
    text-align: left;
  }}
  th {{ background: #F6F3EC; color: #171C24; font-weight: 700; }}
  td.num, th.num {{ text-align: right; font-family: Consolas, monospace; }}
  figure {{
    margin: 3.5pt 0 5pt;
    padding: 3pt;
    border: 1px solid #CFC8B8;
    background: #F6F3EC;
    text-align: center;
  }}
  figure img {{
    max-width: 100%;
    height: auto;
    display: block;
    margin: 0 auto;
  }}
  figcaption {{
    font-size: 7.2pt;
    color: #4B5563;
    margin-top: 2pt;
    text-align: left;
  }}
  .note-box {{
    background: #F6F3EC;
    border-left: 3px solid #B83222;
    padding: 4pt 7pt;
    margin: 4pt 0;
    font-size: 7.8pt;
  }}
  .page-foot {{
    border-top: 0.8px solid #CFC8B8;
    padding-top: 3pt;
    font-size: 7.1pt;
    color: #4B5563;
    display: flex;
    justify-content: space-between;
    font-family: Consolas, monospace;
  }}
  .grid-2 {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8pt;
  }}
</style>
</head>
<body>

<!-- HALAMAN 1 -->
<section class="page">
  <div>
    <div class="doc-head">
      <div>
        <div class="kicker">LAPORAN TUGAS BESAR UAS | CAK4XBB3 VISUALISASI DATA</div>
        <h1>Dua Dekade Pertumbuhan Rilis Game Steam (2006 sampai 2025)</h1>
        <div style="font-size:8.6pt;color:#4B5563;margin-top:3pt;">Analisis Deret Waktu, Pemodelan Tren, dan Atlas Interaktif Beranimasi (Vercel)</div>
      </div>
      <div class="team-box">
        <div><strong>Muhammad Haris Azmi</strong><span class="mono">103012300044</span></div>
        <div><strong>Adika Ghivan Pratama</strong><span class="mono">103012300212</span></div>
        <div><strong>Raihan M. Althaf Husen</strong><span class="mono">103012300139</span></div>
        <div><strong>Darrel Saverio</strong><span class="mono">103012300426</span></div>
      </div>
    </div>

    <h2>1. Pendahuluan</h2>
    <p>Steam merupakan platform distribusi digital game PC terbesar di dunia yang dikelola Valve sejak 2003. Selama dua dekade terakhir, ekosistem penerbitan game di Steam mengalami perubahan struktural yang drastis: mulai dari kurasi manual tertutup pada 2006 sampai 2012, peluncuran <strong>Steam Greenlight</strong> pada 2012, hingga <strong>Steam Direct</strong> pada 2017 yang mengganti seleksi komunitas dengan biaya publikasi tetap.</p>
    <p>Topik ini menarik dianalisis sebagai data deret waktu (<em>time series</em>) karena stempel tanggal rilis merekam secara langsung dampak perubahan kebijakan platform, efek pandemi COVID-19 (2020 sampai 2021), serta ledakan pengembang independen. Pertanyaan analitis yang dijawab dalam tugas ini meliputi:</p>
    <ol>
      <li>Bagaimana pola pertumbuhan utama jumlah rilis game baru Steam per bulan dan per tahun dari 2006 sampai 2025?</li>
      <li>Bagaimana komposisi segmen harga (gratis, ekonomis, menengah, premium) dan akumulasi katalog berkembang?</li>
      <li>Genre apa yang mendominasi lonjakan rilis dan bagaimana perbandingan trennya tanpa kekacauan <em>spaghetti chart</em>?</li>
      <li>Kapan pola musiman bulanan dan hari rilis mingguan mencapai titik terpadat di Steam?</li>
      <li>Bagaimana trade-off ukuran window <em>Moving Average</em> terhadap kehilangan data awal (NaN) serta model fitting matematika mana yang paling akurat menangkap tren?</li>
    </ol>

    <h2>2. Dataset &amp; Pipeline Pembersihan Data</h2>
    <table>
      <tr><th style="width:27%;">Atribut</th><th>Keterangan</th></tr>
      <tr><td>Nama Dataset</td><td><strong>Steam Games Dataset</strong> (oleh FronkonGames, lisensi MIT)</td></tr>
      <tr><td>URL Sumber Kaggle</td><td class="mono">https://www.kaggle.com/datasets/fronkongames/steam-games-dataset</td></tr>
      <tr><td>URL Mirror Resmi Publik</td><td class="mono">https://huggingface.co/datasets/FronkonGames/steam-games-dataset (data/train-00000-of-00001.parquet)</td></tr>
      <tr><td>Granularitas Waktu</td><td>Harian (7.305 hari kontinu), Bulanan (240 bulan), dan Tahunan (20 tahun penuh: 2006 sampai 2025)</td></tr>
      <tr><td>Jumlah Observasi</td><td>Mentah: <strong>124.146</strong> entri (1997-06-30 s.d. 2026-09-08) &rarr; Bersih: <strong>114.372</strong> game terpublikasi</td></tr>
      <tr><td>Variabel Utama</td><td><span class="mono">appID, name, release_date, price, genres, windows, mac, linux, positive, negative</span></td></tr>
    </table>

    <figure>
      <img src="{fig_dir}/fig0_data_pipeline.png" style="max-height:66mm;" alt="Pipeline pembersihan data Steam Games Dataset">
      <figcaption><strong>Gambar 1.</strong> Tahapan penyaringan dataset mentah (124.146 entri unik, 0 tanggal gagal parse) menjadi 114.372 entri rilis penuh 2006 sampai 2025.</figcaption>
    </figure>

    <div class="note-box">
      <strong>Temuan Kualitas Data:</strong> Seluruh <strong>8.135 entri Playtest</strong> pada snapshot memiliki harga $0,00 dan 0 ulasan sehingga bukan rilis komersial. Menyaring Playtest mencegah inflasi +15% pada 2025 dan menggeser puncak bulanan dari Oktober ke <strong>November 2025 (2.253 rilis)</strong>. Selain itu, 309 entri berharga di atas $100 (hingga $999,98) dibatasi khusus saat menghitung rata-rata dan median harga.
    </div>
  </div>
  <div class="page-foot"><span>Steam Release Atlas | Laporan UAS CAK4XBB3</span><span>Halaman 1 dari 5</span></div>
</section>

<!-- HALAMAN 2 -->
<section class="page">
  <div>
    <h2>3. Visualisasi Time Series Wajib (Bagian 1)</h2>

    <h3>3.1 Line Plot: Pola Utama Rilis Game Baru per Bulan (2006 sampai 2025)</h3>
    <figure>
      <img src="{fig_dir}/fig1_line_plot.png" style="max-height:78mm;" alt="Line plot rilis bulanan Steam">
      <figcaption><strong>Gambar 2.</strong> Line plot 240 bulan penuh beserta anotasi tonggak sejarah Valve dan puncak November 2025.</figcaption>
    </figure>
    <p>Grafik garis menunjukkan tiga rezim pertumbuhan yang jelas. Pada era kurasi ketat (2006 sampai 2012), rilis tahunan bertahan di bawah 350 game per tahun (69 game pada 2006). Peluncuran <strong>Steam Greenlight (Agu 2012)</strong> mendorong lonjakan tajam dari 467 game (2013) ke 1.523 game (2014). Setelah <strong>Steam Direct (Jun 2017)</strong>, volume melonjak ke 7.461 pada 2018, mengalami jeda penurunan tipis pada 2019 (7.242 game, -2,9%), lalu berakselerasi tajam pascapandemi 2020 hingga mencetak rekor tahunan <strong>21.713 game (2025)</strong> dan puncak bulanan <strong>2.253 game (November 2025)</strong>. Rekor harian tertinggi terjadi pada <strong>23 Oktober 2025 (168 rilis dalam satu hari)</strong>.</p>

    <h3>3.2 Area Plot: Komposisi Segmen Harga &amp; Akumulasi Katalog</h3>
    <figure>
      <img src="{fig_dir}/fig2_area_plot.png" style="max-height:76mm;" alt="Stacked area harga dan kumulatif Steam">
      <figcaption><strong>Gambar 3.</strong> Kiri: Stacked area segmen harga tahunan. Kanan: Kurva area akumulasi katalog 2006 sampai 2025.</figcaption>
    </figure>
    <p>Pendekatan <em>stacked area</em> menekankan skala absolut serta komposisi harga setiap tahun. Segmen <strong>Ekonomis (&lt;$10)</strong> selalu membentuk lapisan terbesar pasca-2013, sementara game <strong>Gratis ($0)</strong> menyumbang <strong>18.061 entri (15,8%)</strong> dari total katalog bersih. Median harga game berbayar tercatat hanya <strong>$3,49 USD</strong> (rata-rata $5,42 setelah eksklusi 309 outlier &gt;$100). Di sisi kanan, kurva kumulatif membuktikan konsentrasi waktu yang ekstrem: titik tengah 50% katalog tercapai pada 2022, dan <strong>56,4% dari seluruh game 2006 sampai 2025 baru terbit sejak tahun 2022</strong>.</p>

    <table>
      <tr><th>Indikator Katalog (2006 sampai 2025)</th><th class="num">Jumlah</th><th class="num">Persentase</th><th>Catatan</th></tr>
      <tr><td>Game Berbayar (&gt; $0)</td><td class="num">96.311</td><td class="num">84,2%</td><td>Median $3,49 | Mean $5,42 (cap &le; $100)</td></tr>
      <tr><td>Game Gratis ($0)</td><td class="num">18.061</td><td class="num">15,8%</td><td>Mencakup F2P dan game indie gratis</td></tr>
      <tr><td>Dukungan macOS / Linux</td><td class="num">21.273 / 15.669</td><td class="num">18,6% / 13,7%</td><td>Dihitung dari flag boolean platform</td></tr>
      <tr><td>Game dengan Ulasan (&ge; 1 review)</td><td class="num">82.923</td><td class="num">72,5%</td><td>31.449 game rilis tanpa ulasan tercatat</td></tr>
    </table>
  </div>
  <div class="page-foot"><span>Steam Release Atlas | Laporan UAS CAK4XBB3</span><span>Halaman 2 dari 5</span></div>
</section>

<!-- HALAMAN 3 -->
<section class="page">
  <div>
    <h2>3. Visualisasi Time Series Wajib (Bagian 2)</h2>

    <h3>3.3 Multiple Time Series: Perbandingan 6 Genre Utama (Direct Labeling)</h3>
    <figure>
      <img src="{fig_dir}/fig3_multiple_time_series.png" style="max-height:84mm;" alt="Multiple time series genre dengan direct labeling">
      <figcaption><strong>Gambar 4.</strong> Tren tahunan enam genre teratas dengan label langsung (direct labeling) di ujung kanan tanpa kotak legenda terpisah.</figcaption>
    </figure>
    <p>Untuk mencegah efek <em>spaghetti chart</em>, seluruh seri diberi label langsung di ujung kanan garis disertai algoritma penyesuaian jarak vertikal agar label tidak bertumpuk. Tag <strong>Indie</strong> memimpin sejak 2014 dan muncul pada <strong>80.552 game (70,4% katalog)</strong>, dengan 15.378 rilis pada 2025. <strong>Casual (10.119)</strong> mantap di urutan kedua sejak 2018, sedangkan <strong>Adventure (8.370)</strong> menyalip tipis <strong>Action (8.024)</strong> pada 2025. <strong>Simulation (5.275)</strong> dan <strong>Strategy (4.444)</strong> tumbuh lebih moderat tetapi tetap konsisten menanjak.</p>

    <h3>3.4 Seasonal Plot &amp; Calendar Heatmap: Pola Musiman Ganda</h3>
    <figure>
      <img src="{fig_dir}/fig4_seasonal_heatmap.png" style="max-height:84mm;" alt="Heatmap dan profil musiman Steam">
      <figcaption><strong>Gambar 5.</strong> Heatmap tahun kali bulan (skala akar kuadrat), overlay musiman 2021 sampai 2025, dan rata-rata rilis per hari dalam minggu.</figcaption>
    </figure>
    <p>Kombinasi heatmap dan overlay lima tahun terakhir mengungkap dua pola periodik kuat. Pertama, secara <strong>tahunan</strong>, rilis game memuncak konsisten pada <strong>Oktober dan November</strong> (kotak hitam menandai puncak November 2025: 2.253 game) tepat sebelum musim diskon besar <em>Autumn</em> dan <em>Winter Sale</em>, lalu melandai di Desember sampai Februari. Kedua, secara <strong>mingguan</strong>, rilis terkonsentrasi pada hari kerja, terutama <strong>Jumat (24,3 game/hari)</strong> dan <strong>Kamis (24,2 game/hari)</strong>, hampir lima kali lebih tinggi dibanding <strong>Sabtu (4,9)</strong> dan <strong>Minggu (5,0)</strong>.</p>
  </div>
  <div class="page-foot"><span>Steam Release Atlas | Laporan UAS CAK4XBB3</span><span>Halaman 3 dari 5</span></div>
</section>

<!-- HALAMAN 4 -->
<section class="page">
  <div>
    <h2>4. Analisis Tren: Moving Average &amp; Fitting Model Matematika</h2>

    <h3>4.1 Moving Average Multi-Window &amp; Trade-off Kehilangan Data Awal (NaN)</h3>
    <figure>
      <img src="{fig_dir}/fig5_trend_moving_average.png" style="max-height:78mm;" alt="Moving average bulanan dan harian dengan zona NaN">
      <figcaption><strong>Gambar 6.</strong> Perbandingan MA-3 vs MA-12 bulanan (Panel A) serta MA-7, MA-30, MA-90 harian 2023 sampai 2025 (Panel B). Area arsiran merah menandai observasi awal yang berubah menjadi NaN.</figcaption>
    </figure>

    <table>
      <tr><th>Frekuensi Data</th><th>Ukuran Window</th><th class="num">Data NaN Awal</th><th class="num">% Data Hilang</th><th class="num">Simpangan Baku</th><th>Efek Smoothing</th></tr>
      <tr><td>Bulanan (n = 240)</td><td>Aktual</td><td class="num">0 bln</td><td class="num">0,0%</td><td class="num">535,5</td><td>Noise musiman terlihat utuh</td></tr>
      <tr><td>Bulanan (n = 240)</td><td>MA-3</td><td class="num">2 bln</td><td class="num">0,8%</td><td class="num">521,7</td><td>Merapikan lonjakan 1-2 bulan</td></tr>
      <tr><td>Bulanan (n = 240)</td><td>MA-12</td><td class="num">11 bln</td><td class="num">4,6%</td><td class="num">489,3</td><td>Menghapus siklus musiman (-8,6%)</td></tr>
      <tr><td>Harian 2023-2025 (n = 1.096)</td><td>MA-7 / MA-30</td><td class="num">6 / 29 hr</td><td class="num">0,5% / 2,6%</td><td class="num">14,5 / 11,4</td><td>Meredam pola hari kerja vs akhir pekan</td></tr>
      <tr><td>Harian 2023-2025 (n = 1.096)</td><td>MA-90</td><td class="num">89 hr</td><td class="num">8,1%</td><td class="num">9,7</td><td>Sangat halus (-65,4% dari aktual 28,1)</td></tr>
    </table>
    <p><strong>Penjelasan Trade-off:</strong> Setiap <em>rolling mean</em> berukuran <em>w</em> membutuhkan <em>w</em> pengamatan sehingga menghasilkan <strong><em>w &minus; 1</em> nilai NaN di awal seri</strong>. Pemilihan MA-12 bulanan dan MA-90 harian efektif menghapus fluktuasi musiman dan mingguan, namun mengorbankan informasi awal yang paling panjang serta menggeser titik balik tren sedikit ke kanan (<em>phase lag</em>).</p>

    <h3>4.2 Fitting Model Matematika (numpy.polyfit) &amp; Evaluasi Residual</h3>
    <figure>
      <img src="{fig_dir}/fig6_trend_fitting.png" style="max-height:66mm;" alt="Perbandingan fitting model matematika dan residual">
      <figcaption><strong>Gambar 7.</strong> Evaluasi empat kurva tren pada rilis bulanan 2006 sampai 2025 disertai diagram residual Polinomial Ordo 3.</figcaption>
    </figure>

    <table>
      <tr><th>Model Matematika (Bulanan, n = 240)</th><th class="num">R&sup2;</th><th class="num">RMSE</th><th class="num">MAE</th><th>Interpretasi Kecocokan</th></tr>
      <tr><td>Linear (Polinomial Ordo 1)</td><td class="num">0,8280</td><td class="num">222,10</td><td class="num">175,68</td><td>Melewatkan kelengkungan awal dan akhir</td></tr>
      <tr><td>Polinomial Ordo 2</td><td class="num">0,9661</td><td class="num">98,56</td><td class="num">66,59</td><td>Sangat baik mengikuti akselerasi kuadratik</td></tr>
      <tr><td><strong>Polinomial Ordo 3 (Terbaik)</strong></td><td class="num"><strong>0,9694</strong></td><td class="num"><strong>93,64</strong></td><td class="num"><strong>62,66</strong></td><td>Paling akurat; residual membesar pada 2024-2025</td></tr>
      <tr><td>Eksponensial (log1p-linear)</td><td class="num">0,4753</td><td class="num">387,87</td><td class="num">205,58</td><td>Overestimate tajam pasca-2020</td></tr>
    </table>
  </div>
  <div class="page-foot"><span>Steam Release Atlas | Laporan UAS CAK4XBB3</span><span>Halaman 4 dari 5</span></div>
</section>

<!-- HALAMAN 5 -->
<section class="page">
  <div>
    <h2>5. Aplikasi Web Interaktif &amp; Animasi (Deploy Vercel)</h2>
    <p>Untuk memenuhi kebutuhan UAS terkait hasil yang <strong>beranimasi dan interaktif</strong>, tim membangun aplikasi web statis bernama <strong>Steam Release Atlas</strong> yang siap di-deploy ke Vercel (<code>vercel.json</code>, <code>.vercelignore</code>, total payload data JSON hanya ~452 KB tanpa ketergantungan backend). Seluruh fitur telah diuji melalui Chrome DevTools Protocol dengan 0 error konsol dan lulus audit kontras WCAG AA pada mode terang maupun gelap.</p>

    <figure>
      <img src="{fig_dir}/vercel_desktop_preview.png" style="max-height:66mm;" alt="Pratinjau aplikasi web interaktif Steam Release Atlas di Vercel">
      <figcaption><strong>Gambar 8.</strong> Tampilan antarmuka web interaktif Steam Release Atlas (Plat 01: animasi timeline scrubber dengan kontrol kecepatan, granularitas, dan penanda tonggak sejarah Valve).</figcaption>
    </figure>

    <div class="grid-2">
      <div style="background:#F6F3EC;border:1px solid #CFC8B8;padding:6pt 8pt;font-size:8.2pt;">
        <strong>Fitur Interaktif &amp; Animasi Utama</strong>
        <ul>
          <li>Timeline Play/Pause &amp; Scrubber (0,5x/1x/2x)</li>
          <li>Morphing Stacked Area (Harga / Kumulatif / OS)</li>
          <li>Direct Labeling interaktif &amp; isolasi garis saat hover</li>
          <li>Heatmap Drilldown: klik sel &rarr; modal 8 game nyata + link Steam</li>
          <li>Live Trend Lab: slider MA + zona NaN &amp; persamaan live</li>
          <li>Animasi Genre Race (2006 sampai 2025) &amp; tabel pencarian 180 game</li>
        </ul>
      </div>
      <div style="background:#F6F3EC;border:1px solid #CFC8B8;padding:6pt 8pt;font-size:8.2pt;">
        <strong>Kesiapan Aksesibilitas &amp; Teknis Vercel</strong>
        <ul>
          <li>Mode gelap Steam (default) &amp; toggle mode terang</li>
          <li>Responsif 1440px, tablet 820px, dan ponsel 390px tanpa overflow</li>
          <li>Navigasi keyboard penuh (Tab, Enter, Escape) &amp; fokus kontras</li>
          <li>Mendukung <code>prefers-reduced-motion</code> &amp; tombol jeda eksplisit</li>
          <li>State lengkap: Loading, Error (retry), dan Empty (reset filter)</li>
          <li>Tautan deploy: <span class="mono">[ISI_URL_VERCEL_SETELAH_DEPLOY]</span></li>
        </ul>
      </div>
    </div>

    <h2>6. Kesimpulan</h2>
    <h3>Insight Kunci (6 Poin Terukur)</h3>
    <ol>
      <li><strong>Pertumbuhan tiga rezim:</strong> Rilis tahunan meningkat dari <strong>69 game (2006)</strong> menjadi <strong>21.713 game (2025)</strong> seiring transisi dari kurasi manual ke Greenlight (2012) dan Steam Direct (2017).</li>
      <li><strong>Efek pembersihan Playtest:</strong> Penyaringan <strong>8.135 entri Playtest</strong> ($0 dan 0 ulasan) mencegah distorsi volume 2025 dan menggeser puncak bulanan ke <strong>November 2025 (2.253 rilis)</strong>.</li>
      <li><strong>Konsentrasi katalog modern &amp; harga terjangkau:</strong> Sebanyak <strong>56,4% katalog 2006 sampai 2025</strong> terbit sejak 2022; segmen gratis mencapai 15,8% dan median game berbayar hanya <strong>$3,49 USD</strong>.</li>
      <li><strong>Dominasi Indie dan pergeseran Casual/Adventure:</strong> Tag <strong>Indie</strong> mengisi 70,4% katalog (80.552 game), sementara pada 2025 <strong>Casual (10.119)</strong> di peringkat 2 dan <strong>Adventure (8.370)</strong> menyalip <strong>Action (8.024)</strong>.</li>
      <li><strong>Musiman ganda:</strong> Puncak tahunan terjadi pada <strong>Oktober dan November</strong>, sedangkan puncak mingguan jatuh pada <strong>Jumat (24,3/hari)</strong> dan <strong>Kamis (24,2/hari)</strong> dibanding akhir pekan (~5/hari).</li>
      <li><strong>Keunggulan fitting polinomial:</strong> Model <strong>Polinomial Ordo 3 (R&sup2; = 0,9694; RMSE = 93,64)</strong> menangkap kelengkungan data jauh lebih akurat dibanding Linear (0,8280) maupun Eksponensial (0,4753).</li>
    </ol>

    <h3>Kendala &amp; Rencana Pengembangan Lanjutan</h3>
    <p>Keterbatasan utama dataset adalah kolom harga yang bersifat snapshot toko (bukan harga rilis historis), keberadaan 309 outlier di atas $100, serta data 2026 yang belum penuh. Jika waktu lebih panjang tersedia, analisis dapat dilanjutkan dengan dekomposisi formal STL/SARIMA dan penggabungan data jumlah pemain aktif historis untuk menilai sisi permintaan pasar.</p>

    <h2>7. Ringkasan Deklarasi Penggunaan AI</h2>
    <p style="font-size:8.1pt;"><em>"Kami, Muhammad Haris Azmi (103012300044), Adika Ghivan Pratama (103012300212), Raihan Muhammad Althaf Husen (103012300139), dan Darrel Saverio (103012300426), menyatakan menggunakan Google Gemini / Antigravity sebagai alat bantu scripting preprocessing data, visualisasi Matplotlib/Plotly/web Vercel, dan penataan dokumen laporan. Seluruh interpretasi, insight, dan kesimpulan merupakan hasil pemahaman kami sendiri."</em> Rincian tabel dan log prompt lengkap dilampirkan terpisah pada <code>Deklarasi_Penggunaan_AI.pdf</code>, <code>DEKLARASI_AI.md</code>, dan <code>Screenshot_AI_103012300044</code>.</p>
  </div>
  <div class="page-foot"><span>Steam Release Atlas | Laporan UAS CAK4XBB3</span><span>Halaman 5 dari 5</span></div>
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
<title>Deklarasi Penggunaan AI: Kelompok Steam Release Atlas</title>
<style>
  @page { size: A4 portrait; margin: 16mm; }
  body { font-family: 'Segoe UI', Calibri, Arial, sans-serif; color: #171C24; font-size: 9.8pt; line-height: 1.5; margin: 0; }
  .head { border-bottom: 2px solid #171C24; padding-bottom: 8pt; margin-bottom: 14pt; }
  .kicker { font-family: Consolas, monospace; font-size: 8pt; color: #B83222; font-weight: 700; }
  h1 { font-family: Georgia, serif; font-size: 18pt; margin: 3pt 0 2pt; }
  h2 { font-family: Georgia, serif; font-size: 12.5pt; color: #1F364D; border-bottom: 1px solid #CFC8B8; padding-bottom: 3pt; margin: 14pt 0 6pt; }
  blockquote { background: #F6F3EC; border-left: 3px solid #1F364D; margin: 8pt 0 12pt; padding: 8pt 12pt; font-style: italic; }
  table { width: 100%; border-collapse: collapse; margin: 8pt 0 12pt; font-size: 8.8pt; }
  th, td { border: 1px solid #CFC8B8; padding: 6pt 7pt; text-align: left; vertical-align: top; }
  th { background: #F6F3EC; font-weight: 700; }
  .prompt-card { border: 1px solid #CFC8B8; background: #FAF8F4; padding: 8pt 10pt; margin-bottom: 8pt; font-size: 8.8pt; }
  .prompt-card strong { color: #1F364D; }
  code { font-family: Consolas, monospace; font-size: 8.4pt; background: #EFEAE0; padding: 1pt 3pt; }
</style>
</head>
<body>
  <div class="head">
    <div class="kicker">LEMBAR DEKLARASI PENGGUNAAN ARTIFICIAL INTELLIGENCE (AI)</div>
    <h1>CAK4XBB3 Visualisasi Data: Tugas Besar UAS</h1>
    <div style="font-size:9pt;color:#4B5563;">Topik: Analisis Deret Waktu Ekosistem Rilis Game Steam (2006 sampai 2025)</div>
  </div>

  <h2>Pernyataan Orisinalitas dan Tanggung Jawab</h2>
  <blockquote>
    "Saya/Kami, <strong>Muhammad Haris Azmi / 103012300044</strong>, <strong>Adika Ghivan Pratama / 103012300212</strong>, <strong>Raihan Muhammad Althaf Husen / 103012300139</strong>, dan <strong>Darrel Saverio / 103012300426</strong>, menyatakan bahwa kami <strong>menggunakan</strong> alat AI generatif dalam pengerjaan tugas ini. Seluruh interpretasi, insight, dan kesimpulan yang disampaikan merupakan hasil pemahaman kami sendiri."
  </blockquote>

  <h2>Tabel Rincian Penggunaan AI Generatif</h2>
  <table>
    <tr><th style="width:5%;">No</th><th style="width:20%;">Nama Tools AI</th><th style="width:23%;">Bagian yang Dibantu</th><th>Bentuk Bantuan / Tujuan Prompt</th><th style="width:14%;">Tingkat Ketergantungan</th></tr>
    <tr><td>1</td><td>Google Gemini / Antigravity</td><td>Eksplorasi &amp; Preprocessing Data</td><td>Membantu menulis skrip Python pembersihan <code>steam_games.parquet</code> (124.146 entri), identifikasi 8.135 entri Playtest, pembatasan 309 outlier harga &gt;$100, serta agregasi CSV/JSON harian, bulanan, dan tahunan.</td><td>Sedang</td></tr>
    <tr><td>2</td><td>Google Gemini / Antigravity</td><td>Visualisasi Matplotlib, Seaborn, Plotly &amp; Web Vercel</td><td>Membantu merancang sintaks direct labeling tanpa tumpang tindih, zona NaN <code>axvspan</code>, perbandingan <code>numpy.polyfit</code>, animasi <code>FuncAnimation</code>, dan antarmuka web statis HTML/CSS/SVG siap deploy ke Vercel.</td><td>Sedang</td></tr>
    <tr><td>3</td><td>Google Gemini / Antigravity</td><td>Laporan, Slide &amp; Audit Rubrik</td><td>Membantu penataan laporan PDF 5 halaman, slide PPTX 10 slide, naskah presentasi, dan pengujian kesesuaian rubrik serta aksesibilitas antislop.</td><td>Rendah</td></tr>
  </table>

  <h2>Log Ringkas Prompting yang Dipakai</h2>
  <div class="prompt-card">
    <strong>Sesi 1: Analisis Ketentuan Tugas &amp; Pengambilan Dataset Steam</strong><br>
    <em>Prompt:</em> Meminta pembacaan <code>Midterm Project.pdf</code>, penggunaan dataset <code>fronkongames/steam-games-dataset</code>, serta penambahan fitur animasi dan interaktif sesuai permintaan dosen UAS.<br>
    <em>Respons AI:</em> Merangkum seluruh syarat 4 halaman PDF, mengunduh mirror resmi FronkonGames dari Hugging Face (karena Kaggle mengembalikan HTTP 404 tanpa login), dan mengaudit 124.146 baris data.
  </div>
  <div class="prompt-card">
    <strong>Sesi 2: Web Interaktif Siap Deploy Vercel &amp; Penerapan Antislop</strong><br>
    <em>Prompt:</em> Menetapkan deployment Vercel, mencantumkan nama dan NIM 4 anggota kelompok, serta menerapkan skill antislop pada pembuatan antarmuka web.<br>
    <em>Respons AI:</em> Merancang <code>DESIGN.md</code>, memeriksa rasio kontras WCAG AA di kedua tema, lalu membangun aplikasi web statis modular dengan enam plate visualisasi interaktif beranimasi.
  </div>
  <div class="prompt-card">
    <strong>Sesi 3: Notebook Runnable, Audit Visual &amp; Dokumen Akhir</strong><br>
    <em>Prompt:</em> Lanjutkan penyelesaian notebook, laporan, slide presentasi, dan verifikasi penuh seluruh hasil agar memenuhi semua ketentuan UAS.<br>
    <em>Respons AI:</em> Mengeksekusi notebook <code>.ipynb</code> end-to-end tanpa error, memperbaiki overlap label pada grafik musiman/MA serta bug <code>text.parse_math</code> pada Matplotlib, lalu membangun PDF laporan, slide, dan verifikasi Chrome CDP.
  </div>

  <h2>Metode Lampiran Bukti Screenshot Prompting</h2>
  <p>Sesuai Bagian 6 pada <code>Midterm Project.pdf</code> (Opsi <strong>b</strong>), tangkapan layar asli percakapan AI disimpan terpisah dengan nama berkas <code>Screenshot_AI_103012300044.pdf</code> (atau kumpulan gambar <code>Screenshot_AI_103012300044.png</code>) dan dikumpulkan bersama berkas <code>docs/DEKLARASI_AI.md</code>. Pastikan tangkapan layar menampilkan nama platform AI, prompt yang diajukan, dan respons yang diberikan.</p>
</body>
</html>
"""
    out_html = REPORT_DIR / "deklarasi_ai.html"
    out_html.write_text(html, encoding="utf-8")
    return out_html


def main() -> None:
    report_html = build_report_html()
    ai_html = build_ai_decl_html()
    render_pdf(report_html, REPORT_DIR / "Laporan_Tugas_Besar_UAS_Visdat.pdf")
    render_pdf(ai_html, REPORT_DIR / "Deklarasi_Penggunaan_AI.pdf")

    # Verify exact PDF page counts
    for pdf_path in [REPORT_DIR / "Laporan_Tugas_Besar_UAS_Visdat.pdf", REPORT_DIR / "Deklarasi_Penggunaan_AI.pdf"]:
        raw = pdf_path.read_bytes()
        pages = raw.count(b"/Type /Page\n") + raw.count(b"/Type /Page ") + raw.count(b"/Type /Page/")
        print(f"Page count check [{pdf_path.name}]: ~{pages} pages")


if __name__ == "__main__":
    main()
