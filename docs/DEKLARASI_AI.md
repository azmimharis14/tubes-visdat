# LEMBAR DEKLARASI PENGGUNAAN ARTIFICIAL INTELLIGENCE (AI)
## Tugas Besar Akhir Semester (UAS) | CAK4XBB3 Visualisasi Data

### Pernyataan Orisinalitas dan Tanggung Jawab
> "Saya/Kami, **Muhammad Haris Azmi / 103012300044**, **Adika Ghivan Pratama / 103012300212**, **Raihan Muhammad Althaf Husen / 103012300139**, dan **Darrel Saverio / 103012300426**, menyatakan bahwa kami **menggunakan** alat AI generatif dalam pengerjaan tugas ini. Seluruh interpretasi, insight, dan kesimpulan yang disampaikan merupakan hasil pemahaman kami sendiri."

---

### Tabel Rincian Penggunaan AI Generatif

| No  | Nama Tools AI               | Bagian yang Dibantu                               | Bentuk Bantuan / Tujuan Prompt                                                                                                                                                                                                          | Tingkat Ketergantungan |
| --- | --------------------------- | ------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------- |
| 1   | Google Gemini               | Eksplorasi & Preprocessing Data                   | Membantu menulis skrip Python untuk membaca `steam_games.parquet` (124.146 entri), mendeteksi 8.135 entri Playtest serta 309 outlier harga >$100, dan menghasilkan agregasi CSV/JSON harian, bulanan, serta tahunan (2006 sampai 2025). | Sedang                 |
| 2   | Google Gemin                | Visualisasi Matplotlib, Seaborn, Plotly & Animasi | Membantu merancang kode *direct labeling* anti-tumpang tindih, area arsiran NaN `axvspan`, perbandingan fitting `numpy.polyfit` + residual, serta animasi `FuncAnimation` dan web app interaktif HTML/CSS/SVG siap deploy di Vercel.    | Sedang                 |
| 3   | Google Gemini / Antigravity | Dokumen Laporan, Slide & Pemeriksaan Rubrik       | Membantu menyusun struktur laporan PDF 5 halaman, slide presentasi PPTX 10 slide, dan memastikan kesesuaian seluruh komponen terhadap panduan `Midterm Project.pdf`.                                                                    | Rendah                 |

---

### Log Riwayat Prompting (Ringkasan Prompt & Respons)

#### Sesi 1: Analisis Ketentuan Tugas & Pemilihan Dataset Steam
- **Pengguna (User):**
  `"gw punya tubes C:\Users\mhari\Downloads\Midterm Project.pdf ... lalu untuk dataset kami mau pakai dataset ini: https://www.kaggle.com/datasets/fronkongames/steam-games-dataset. nah lalu dari dosen aku diminta untuk harus ada animasi dan interaktif di hasil nya ..."`
- **Tujuan Prompt:**
  Memetakan seluruh ketentuan tugas dari PDF, memeriksa ketersediaan dataset publik FronkonGames, dan merencanakan implementasi visualisasi wajib serta fitur animasi dan interaktif.
- **Ringkasan Respons AI:**
  AI mengekstrak seluruh ketentuan 4 halaman PDF (4 visualisasi wajib, analisis tren MA + fitting + trade-off NaN, notebook runnable, laporan 3 sampai 5 halaman, slide maks. 10 slide, video maks. 10 menit, dan deklarasi AI). Karena endpoint Kaggle mengembalikan HTTP 404 tanpa login, AI menggunakan mirror resmi pembuat dataset di Hugging Face (`FronkonGames/steam-games-dataset`, `data/train-00000-of-00001.parquet`).

#### Sesi 2: Arah Web Vercel, Anggota Kelompok & Penerapan Antislop
- **Pengguna (User):**
  `"nanti bakal di tampilin di vercell jadi harus bagus juga di vercel. dan untuk nama tim dan anggota: MUHAMMAD HARIS AZMI 103012300044 | ADIKA GHIVAN PRATAMA 103012300212 | RAIHAN MUHAMMAD ALTHAF HUSEN 103012300139 | DARREL SAVERIO 103012300426. dan untuk web ini gunakan skill antislop ya."`
- **Tujuan Prompt:**
  Membangun antarmuka web interaktif dan beranimasi siap deploy di Vercel menggunakan prinsip desain dan aksesibilitas antislop (tanpa template generik, kontras WCAG AA, responsif, keyboard-accessible).
- **Ringkasan Respons AI:**
  AI menyusun `DESIGN.md` dengan tema *Warm Archival Paper* dan toggle mode gelap, membangun web statis modular (`index.html`, `styles.css`, `app.js`, `vercel.json`, `.vercelignore`) yang memuat JSON agregasi data asli 114.372 game Steam, lengkap dengan timeline scrubber beranimasi, morphing area plot, direct labeling multi-series, heatmap dengan modal drilldown game nyata, live Moving Average + NaN lab, serta animasi genre race 2006 sampai 2025.

#### Sesi 3: Notebook, Verifikasi Visual Grafik & Dokumen Pengumpulan
- **Tujuan Prompt:**
  Menyusun notebook `.ipynb` yang lolos `Run All` tanpa error, memperbaiki overlap label grafik dan parsing simbol `$` pada Matplotlib, serta menghasilkan laporan PDF 5 halaman, slide 10 halaman, dan naskah video presentasi.
- **Ringkasan Respons AI:**
  AI memvalidasi seluruh gambar hasil render (memperbaiki tumpang tindih label pada `fig4` dan `fig5` serta menonaktifkan `text.parse_math` agar rentang `$10-$30` tidak rusak), mengeksekusi notebook end-to-end dengan `nbclient`, lalu menyusun laporan PDF, slide PPTX, dan naskah presentasi 9 menit 30 detik.

---

### Petunjuk Lampiran Bukti Screenshot Prompting (Opsi b - PDF Halaman 4)
Sesuai ketentuan Bagian 6 pada `Midterm Project.pdf`, lampiran screenshot **wajib berupa tangkapan layar asli** dari percakapan yang dilakukan oleh anggota kelompok:
1. Ambil tangkapan layar tampilan percakapan AI ini (pastikan terlihat nama platform AI, prompt pengguna, dan jawaban AI).
2. Simpan file gambar dengan nama `Screenshot_AI_103012300044.png` (atau gabungkan beberapa gambar menjadi `Screenshot_AI_103012300044.pdf`).
3. Lampirkan bersama `DEKLARASI_AI.md` dan `Deklarasi_Penggunaan_AI.pdf` saat pengumpulan.
