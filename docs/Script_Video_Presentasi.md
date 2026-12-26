# Naskah Video Presentasi UAS Visualisasi Data (Target Durasi: 9 menit 30 detik)

**Judul:** Dua Dekade Pertumbuhan Rilis Game Steam (2006 sampai 2025)
**Media:** Slide Presentasi (10 slide) + Demo Langsung Web App Interaktif Vercel
**Batas Maksimal:** 10 menit 00 detik

---

## Pembagian Pembicara
- **Haris (`103012300044`)**: 00:00 sampai 02:20 (Pembuka, Latar Belakang, Dataset & Pembersihan)
- **Adika (`103012300212`)**: 02:20 sampai 04:40 (Line Plot, Area Plot, Multiple Time Series Direct Labeling)
- **Raihan (`103012300139`)**: 04:40 sampai 07:00 (Seasonal Plot/Heatmap, Moving Average + NaN, Model Fitting)
- **Darrel (`103012300426`)**: 07:00 sampai 09:30 (Demo Live Web Vercel Beranimasi, Kesimpulan, Deklarasi AI)

---

### [00:00 - 00:45] Haris | Slide 1 (Cover)
> "Selamat pagi/siang Bapak/Ibu dosen. Kami dari kelompok Steam Release Atlas yang beranggotakan saya Muhammad Haris Azmi, Adika Ghivan Pratama, Raihan Muhammad Althaf Husen, dan Darrel Saverio akan mempresentasikan analisis dan visualisasi data time series dua dekade ekosistem rilis game Steam, dari tahun 2006 sampai 2025."

### [00:45 - 01:30] Haris | Slide 2 (Pendahuluan & Pertanyaan Analitis)
> "Kami memilih Steam karena perubahan kebijakan Valve membentuk tiga fase yang sangat kontras di data waktu: era kurasi ketat 2006 sampai 2012, transisi ke Steam Greenlight pada 2012, lalu Steam Direct pada 2017 yang menurunkan hambatan rilis. Dari sana kami merumuskan lima pertanyaan: bagaimana pola rilis utamanya, struktur harga dan akumulasinya, genre dominan, pola musiman, serta bagaimana performa Moving Average dan model fitting dalam menangkap tren."

### [01:30 - 02:20] Haris | Slide 3 (Dataset & Pipeline Pembersihan)
> "Kami menggunakan data nyata Steam Games Dataset karya FronkonGames yang terdiri dari 124.146 entri mentah di file parquet resmi. Saat eksplorasi awal, kami menemukan 8.135 entri Playtest yang seluruhnya berharga nol dolar dan memiliki nol ulasan. Karena bukan rilis komersial, entri Playtest kami saring bersama 28 entri pra-2006 dan 1.611 entri parsial tahun 2026. Total data bersih yang dianalisis adalah 114.372 game penuh selama 20 tahun, 240 bulan, dan 7.305 hari kontinu tanpa celah."

---

### [02:20 - 03:05] Adika | Slide 4 (Line Plot)
> "Terima kasih Haris. Pada visualisasi wajib pertama, Line Plot bulanan memperlihatkan lompatan besar dari rata-rata kurang dari 10 rilis per bulan di 2006 menjadi rekor 2.253 game hanya dalam satu bulan pada November 2025. Menariknya, pembersihan Playtest tadi mengubah puncak bulanan yang semula tampak di Oktober menjadi November 2025. Kita juga melihat sedikit jeda penurunan di tahun 2019 sebesar minus 2,9 persen sebelum gelombang pandemi 2020 memicu akselerasi berikutnya."

### [03:05 - 03:50] Adika | Slide 5 (Area Plot)
> "Di visualisasi kedua, Stacked Area memperlihatkan bahwa pertumbuhan katalog modern didominasi game gratis sebesar 15,8 persen dan segmen harga ekonomis di bawah 10 dolar. Median harga game berbayar hanya 3,49 dolar. Sementara grafik area kumulatif di kanan menunjukkan betapa terpusatnya rilis baru: sebanyak 56,4 persen dari seluruh katalog 2006 sampai 2025 baru terbit sejak tahun 2022."

### [03:50 - 04:40] Adika | Slide 6 (Multiple Time Series Direct Labeling)
> "Untuk perbandingan genre, kami menghindari kotak legenda standar agar pembaca tidak pusing melihat garis bersilangan. Kami menerapkan direct labeling langsung di ujung kanan dengan penyesuaian jarak vertikal supaya bebas tumpang tindih. Hasilnya jelas: Indie memimpin jauh di 15.378 rilis pada 2025 atau sekitar 70 persen katalog. Di peringkat kedua ada Casual sebanyak 10.119, sementara Adventure di 8.370 menyalip tipis Action di 8.024."

---

### [04:40 - 05:35] Raihan | Slide 7 (Seasonal Plot & Heatmap)
> "Masuk ke pola musiman, heatmap berskala akar kuadrat di sebelah kiri membuat perbedaan kepadatan era awal dan era modern tetap terbaca. Sel berbingkai hitam menandai puncak November 2025. Pada grafik overlay lima tahun terakhir, bulan Oktober dan November selalu melonjak tajam menjelang musim diskon Autumn dan Winter Sale. Di bawahnya, distribusi hari dalam minggu menunjukkan pola yang sama kuat: Jumat dan Kamis rata-rata mencatat sekitar 24 rilis per hari, hampir lima kali lipat dibandingkan Sabtu dan Minggu yang hanya 5 rilis per hari."

### [05:35 - 06:20] Raihan | Slide 8 Bagian Kiri (Moving Average & NaN Trade-off)
> "Pada analisis tren, kami menguji Moving Average pada dua frekuensi. Secara bulanan, MA-12 memangkas noise jangka pendek tetapi mengorbankan 11 bulan awal menjadi NaN. Secara harian pada rentang 2023 sampai 2025, MA-90 menurunkan simpangan baku hingga 65,4 persen, tetapi daerah berarsir merah di awal menunjukkan 89 hari pertama hilang menjadi NaN. Semakin besar window, kurva makin halus namun kehilangan informasi awal dan menggeser puncak sedikit ke kanan."

### [06:20 - 07:00] Raihan | Slide 8 Bagian Kanan (Fitting Model Matematika)
> "Kami juga membandingkan empat model fitting menggunakan numpy polyfit. Model Polinomial Ordo 3 mencatat R-squared tertinggi 0,9694 dengan RMSE 93,6, disusul tipis Polinomial Ordo 2 di 0,9661. Sebaliknya, Linear hanya mencapai 0,8280 dan model Eksponensial justru gagal di 0,4753 karena melesat terlalu tinggi pasca-2020. Grafik residual di bawah menegaskan masih adanya lonjakan musiman serta volatilitas ekstra pada 2024 sampai 2025."

---

### [07:00 - 08:35] Darrel | Slide 9 + LIVE DEMO WEB VERCEL
> *(Transisi bagikan layar tab browser berisi aplikasi Vercel)*
> "Sekarang saya tunjukkan aplikasi web interaktif dan beranimasi kami yang di-deploy ke Vercel, bernama Steam Release Atlas. Pertama di Plat 01, kita bisa menekan tombol Putar untuk menjalankan animasi kronologis 2006 sampai 2025 dan beralih antara bulanan, kuartalan, serta tahunan.
> *(Klik Putar sebentar, lalu geser scrubber ke 2017 & 2025)*
> Di Plat 02, perpindahan antara Komposisi Harga, Kumulatif, dan Dukungan OS langsung menganimasikan area dan memperbarui ringkasan angka di sisi kanan.
> Di Plat 03, hover pada satu genre menyorot garisnya dan meredupkan genre lain.
> Di Plat 04, ini fitur yang paling interaktif: ketika saya klik sel November 2025 pada heatmap, muncul dialog berisi delapan game nyata terpopuler bulan itu lengkap dengan tautan langsung ke Steam Store.
> *(Klik satu sel heatmap lalu tutup dengan tombol Escape)*
> Di Plat 05, kita punya Trend Lab hidup: saat saya geser slider window MA-2 dari 12 ke 30 bulan, zona arsiran NaN langsung melebar dan angka R-squared, RMSE, serta persamaan model ikut dihitung ulang secara real-time di browser.
> Terakhir di Plat 06, tombol Putar Race menganimasikan balapan peringkat genre dari 2006 sampai 2025, berdampingan dengan tabel pencarian 180 game Steam dengan ulasan terbanyak. Web ini juga sudah dilengkapi mode gelap yang ramah proyektor dan dukungan navigasi keyboard penuh."

### [08:35 - 09:30] Darrel | Slide 10 (Kesimpulan & Deklarasi AI)
> "Sebagai penutup, enam temuan kunci kami merangkum transformasi Steam menjadi pasar bervolume tinggi yang sangat dipengaruhi kebijakan platform, dominasi Indie dan segmen harga terjangkau, musiman ganda menjelang akhir tahun dan hari kerja, serta keunggulan model polinomial atas eksponensial. Seluruh harga yang digunakan memiliki keterbatasan karena berupa snapshot toko, dan kami menyarankan analisis lanjutan seperti dekomposisi STL atau SARIMA. Kami juga menyertakan lembar deklarasi penggunaan AI beserta log prompt lengkap sesuai ketentuan mata kuliah. Terima kasih atas perhatiannya."
