# LEMBAR DEKLARASI PENGGUNAAN ARTIFICIAL INTELLIGENCE (AI)
## Proyek Akhir | CAK4XBB3 Visualisasi Data

### Pernyataan Orisinalitas dan Tanggung Jawab
> "Saya/Kami, **Muhammad Haris Azmi / 103012300044**, **Adika Ghivan Pratama / 103012300212**, **Raihan Muhammad Althaf Husen / 103012300139**, dan **Darrel Saverio / 103012300426**, menyatakan bahwa kami **menggunakan** alat AI generatif dalam pengerjaan tugas ini. Seluruh interpretasi, insight, dan kesimpulan yang disampaikan merupakan hasil pemahaman kami sendiri."

---

### Tabel Rincian Penggunaan AI Generatif

| No | Nama Tools AI | Bagian yang Dibantu | Bentuk Bantuan / Tujuan Prompt | Tingkat Ketergantungan |
|---|---|---|---|---|
| 1 | Google Gemini | Eksplorasi & Preprocessing Data | Membantu menulis skrip Python untuk membaca `steam_games.parquet` (124.146 entri), mendeteksi 8.135 entri Playtest serta 309 outlier harga >$100, dan menghasilkan agregasi CSV/JSON harian, bulanan, serta tahunan (2006 sampai 2025). | Sedang |
| 2 | Google Gemini | Visualisasi Matplotlib, Seaborn, Plotly & Animasi | Membantu merancang kode *direct labeling* anti-tumpang tindih, area arsiran NaN `axvspan`, perbandingan fitting `numpy.polyfit` + residual, serta animasi `FuncAnimation` di notebook. | Sedang |
| 3 | Google Gemini / Antigravity | Migrasi Dashboard Chart.js, Verifikasi & Dokumen Akhir | Membantu memigrasikan chart utama web ke Chart.js 4.4.1 (line, stacked area, multi-line, bar, seasonal overlay), menjalankan pengujian Chrome CDP, menyusun laporan 5 halaman, slide 8 halaman, dan naskah presentasi live 10 menit sesuai `Final_Project.pdf`. | Sedang |
| 4 | Google Gemini ([share link](https://share.gemini.google/MmBu1yACt0wS)) | Validasi Statistik & Pemahaman Kode Presentasi | Memvalidasi alasan statistik pembersihan Playtest/outlier, menjelaskan `options.interaction` / `legend` / bug Proxy `TypeError` Chart.js 4, serta menjelaskan trade-off NaN Moving Average dan risiko ekstrapolasi Polinomial Ordo 3. | Rendah |
| 5 | Claude | Review Kesesuaian Rubrik & Revisi | Membantu mengaudit kesesuaian proyek terhadap `Final_Project.pdf` dan menyusun daftar perbaikan `REVISI_UAS_Visdat.md` (penggunaan Chart.js, deployment Vercel, batas 8 slide, struktur laporan, README, dan deklarasi AI). | Rendah |
| 6 | Claude (Claude Code) | Audit Akhir & Revisi Dokumen | Membantu mencocokkan klaim laporan, slide, notebook, dan naskah dengan data, lalu merevisi kalimat yang keliru, tampilan dashboard di HP, dan tata letak slide | Sedang |

*Catatan kejujuran:* Seluruh anggota kelompok memeriksa ulang kode, angka, dan insight sehingga mampu menjelaskan isi dashboard, pembersihan data, serta temuan utama secara mandiri saat sesi tanya jawab bersama dosen.

---

### Log Riwayat Prompting (Ringkasan)

#### Sesi 1: Eksplorasi Dataset Steam & Pembangunan Awal (Google Gemini / Antigravity)
- **Tujuan Prompt:** Membaca dataset publik FronkonGames Steam Games Dataset, membersihkan entri Playtest, menyiapkan grafik deret waktu wajib, dan membuat web visualisasi awal yang interaktif serta beranimasi untuk Vercel.
- **Ringkasan Respons AI:** Mengunduh mirror resmi Hugging Face (`FronkonGames/steam-games-dataset`), membersihkan 124.146 baris menjadi 114.372 game penuh (2006 sampai 2025), serta menyusun skrip Python, notebook `.ipynb`, dan antarmuka web awal.

#### Sesi 2: Audit Revisi Terhadap `Final_Project.pdf` (Claude)
- **Tujuan Prompt:** Memeriksa kesesuaian seluruh berkas proyek terhadap acuan resmi `Final_Project.pdf` (CAK4XBB3 Visualisasi Data).
- **Ringkasan Respons AI:** Mengidentifikasi kesenjangan utama: web belum memakai Chart.js, belum ter-deploy ke Vercel, URL masih placeholder, jumlah slide 10 (melebihi batas maksimal 8 slide), laporan perlu screenshot dashboard Chart.js dan urutan sesuai template, README dan deklarasi AI perlu disesuaikan (termasuk perbaikan typo dan pencantuman seluruh AI).

#### Sesi 3: Eksekusi Revisi Chart.js, Dokumen & QA (Google Gemini / Antigravity)
- **Tujuan Prompt:** Menindaklanjuti seluruh daftar `REVISI_UAS_Visdat.md` (migrasi ke Chart.js 4.4.1 via CDN, perapian slide maksimal 8, laporan 5 halaman sesuai template dengan screenshot dashboard asli, pembaruan README, deklarasi AI, naskah presentasi live, dan verifikasi Chrome CDP).
- **Ringkasan Respons AI:** Memigrasikan 4 chart utama (+ seasonal overlay) ke Chart.js 4.4.1, memperbaiki bug Proxy pada plugin direct label, memverifikasi 0 error konsol/exception via Chrome CDP, mengambil ulang screenshot dashboard, serta membangun ulang seluruh deliverable.

---

#### Sesi 4: Validasi Konsep Statistik & Teknis Chart.js untuk Presentasi (Google Gemini)
- **Tautan Berbagi Asli:** https://share.gemini.google/MmBu1yACt0wS
- **Tujuan Prompt:** Meminta penjelasan terstruktur mengenai validitas pembersihan 8.135 Playtest & pembatasan 309 outlier harga, cara kerja `options.interaction` / `plugins.legend` / Proxy `TypeError` di Chart.js 4.4.1, serta alasan trade-off `w - 1` NaN pada Moving Average dan risiko ekstrapolasi Polinomial Ordo 3.
- **Ringkasan Respons AI:** Gemini memberikan tabel evaluasi bias statistik, analisis dampak dilusi harga sekitar 6,64% jika Playtest tidak dihapus, penjelasan teknis Proxy scriptable option Chart.js, serta poin penjelasan siap presentasi.

---

#### Sesi 5: Audit Akhir & Revisi Dokumen (Claude Code)
- **Tujuan Prompt:** Membaca petunjuk tubes, memeriksa dashboard live, laporan, slide, notebook, naskah, dan deklarasi AI, lalu memperbaiki ketidaksesuaiannya.
- **Ringkasan Respons AI:** Menghitung ulang angka dari `data/*.csv`, menemukan klaim yang tidak cocok (pola Oktober-November, Desember, genre, segmen harga, jumlah macOS/Linux), lalu merevisi kalimat tersebut, tampilan dashboard di HP, dan tata letak slide.

---

### Lampiran Bukti Screenshot Asli Percakapan AI (Opsi b)
Sesuai ketentuan **Bagian 7 pada `Final_Project.pdf`** (Opsi **b**), tangkapan layar asli percakapan dilampirkan pada **`report/Screenshot_AI_103012300044.pdf`** (8 halaman resolusi tinggi):
- **Halaman 2 sampai 7 (Google Gemini, resolusi tinggi 1696×2336 px):** diambil langsung dari tautan berbagi publik resmi `https://share.gemini.google/MmBu1yACt0wS` (validasi pembersihan Playtest/outlier, mekanisme Chart.js 4.4.1 & bug Proxy `TypeError`, serta trade-off NaN Moving Average & risiko ekstrapolasi Poly-3).
- **Halaman 8 (Claude, resolusi asli 1637×827 px):** tangkapan layar asli percakapan **Claude** (*Revisi dokumen markdown*) yang mengaudit proyek terhadap `Final_Project.pdf` dan menghasilkan `REVISI_UAS_Visdat.md`.
