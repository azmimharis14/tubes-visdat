# Naskah Presentasi Live UAS Visualisasi Data (Target: 9 menit 30 detik, Maksimal 10 menit)

**Judul:** Steam Release Atlas: Dua Dekade Rilis Game Steam (2006 sampai 2025)
**Format:** Presentasi live dengan **8 slide** + **demo langsung dari URL Vercel aktif** (bukan `localhost`)
**URL Live:** https://tubes-visdat-iota.vercel.app
**Repository GitHub:** https://github.com/azmimharis14/tubes-visdat

> Catatan: Acuan `Final_Project.pdf` meminta **presentasi live 10 menit** menggunakan URL publik, tanpa kewajiban video rekaman.

---

## Pembagian Pembicara
- **Haris (`103012300044`)**: 00:00 sampai 02:15 (Slide 1 sampai 2: Pembuka, Latar Belakang, Dataset & Pembersihan)
- **Adika (`103012300212`)**: 02:15 sampai 04:30 (Slide 3 sampai 4: Chart.js Line, Area, Multi-Series, dan Musiman/Bar)
- **Raihan (`103012300139`)**: 04:30 sampai 06:15 (Slide 5: Moving Average/NaN, Fitting Model, dan Insight Tren)
- **Darrel (`103012300426`)**: 06:15 sampai 09:30 (Slide 6 sampai 8 + Demo Live URL Vercel: Chart.js Interaktif, Deployment, Kesimpulan & Deklarasi AI)

---

### [00:00 - 00:45] Haris | Slide 1 (Cover)
> "Selamat pagi/siang Bapak/Ibu dosen. Kami dari kelompok Steam Release Atlas: Muhammad Haris Azmi, Adika Ghivan Pratama, Raihan Muhammad Althaf Husen, dan Darrel Saverio. Hari ini kami mendemokan dashboard interaktif berbasis Chart.js yang sudah online di Vercel untuk menganalisis 114.372 rilis game Steam selama 20 tahun, dari 2006 sampai 2025."

### [00:45 - 02:15] Haris | Slide 2 (Pendahuluan & Dataset)
> "Steam menarik dianalisis karena perubahan kebijakan Valve membentuk tiga fase yang kontras: kurasi manual 2006 sampai 2012, Steam Greenlight pada 2012, dan Steam Direct pada 2017. Dataset yang kami gunakan adalah Steam Games Dataset karya FronkonGames (124.146 entri mentah dari mirror Hugging Face). Saat audit data, kami menemukan 8.135 entri Playtest yang seluruhnya berharga $0 dan memiliki nol ulasan. Kami menyaring Playtest bersama 28 entri pra-2006 dan 1.611 entri parsial 2026 sehingga tersisa 114.372 rilis penuh tanpa celah tanggal pada 240 bulan dan 7.305 hari. Selain itu, 309 outlier harga di atas $100 dibatasi khusus saat menghitung rata-rata dan median harga."

### [02:15 - 03:20] Adika | Slide 3 (Chart.js 1 & 2: Line + Stacked Area)
> "Terima kasih Haris. Pada dashboard Chart.js kami, chart pertama berupa Line Plot bulanan menunjukkan lonjakan dari 69 game sepanjang 2006 menjadi 21.713 game pada 2025, dengan rekor bulanan 2.253 game pada November 2025. Pembersihan Playtest memengaruhi puncak ini karena sebelumnya tampak di Oktober. Chart kedua berupa Stacked Area Chart menunjukkan pertumbuhan katalog modern didominasi segmen ekonomis di bawah $10 sebesar 73,9 persen, disusul game gratis 15,8 persen, dengan median harga berbayar hanya $3,49. Secara kumulatif, 56,4 persen seluruh katalog 2006 sampai 2025 baru terbit sejak 2022."

### [03:20 - 04:30] Adika | Slide 4 (Chart.js 3 & 4: Multi-Line Genre + Musiman & Bar Chart)
> "Chart ketiga adalah Multi-Line Chart dengan direct labeling langsung di ujung kanan agar garis tidak saling bertumpuk dengan legenda. Indie memimpin jauh di 15.378 rilis pada 2025 (70,8 persen katalog tahun tersebut), diikuti Casual (10.119), lalu Adventure (8.370) yang sedikit di atas Action (8.024). Chart keempat adalah Bar Chart rata-rata rilis per hari yang dipasangkan dengan heatmap serta overlay 2021 sampai 2025. Pola musimannya ganda: sejak 2022 puncak tahunan konsisten di Oktober dan November menjelang musim diskon besar Valve, sedangkan puncak mingguan berada di Jumat (24,3 game/hari) dan Kamis (24,2 game/hari), hampir lima kali lipat dibanding Sabtu dan Minggu (~5 game/hari)."

### [04:30 - 06:15] Raihan | Slide 5 (Analisis Tren: Moving Average & Fitting)
> "Untuk analisis tren, kami menguji Moving Average bulanan dan harian. Semakin besar ukuran window, simpangan baku turun drastis (MA-90 harian memangkas volatilitas 65,4 persen), tetapi w minus 1 observasi awal hilang menjadi NaN (89 hari pertama pada MA-90). Di sisi pemodelan, kami membandingkan empat kurva numpy.polyfit. Polinomial Ordo 3 meraih R-squared tertinggi 0,9694 (RMSE 93,64), diikuti Ordo 2 di 0,9661. Linear hanya 0,8280 dan Eksponensial gagal di 0,4753 karena melesat terlalu tinggi mulai 2022. Residual yang membesar pada 2024 sampai 2025 juga memperlihatkan masih adanya efek musiman dan lonjakan rilis baru."

### [06:15 - 08:25] Darrel | Slide 6 & 7 + DEMO LIVE URL VERCEL
> *(Buka tab browser berisi URL Vercel aktif, pastikan bukan localhost)*
> "Sekarang saya demokan langsung aplikasi web Steam Release Atlas dari URL Vercel publik. Saat halaman dimuat, keempat KPI utama menjalankan animasi count-up dan seluruh chart Chart.js muncul dengan animasi entrance."
> 1. *(Plat 01 Line Chart):* "Saat hover muncul tooltip rilis baru dan akumulasi. Klik Putar untuk menjalankan animasi linimasa 2006 sampai 2025, geser scrubber ke 2017 atau ganti ke Kuartalan/Tahunan."
> 2. *(Plat 02 Stacked Area):* "Klik legenda Gratis atau Ekonomis untuk menyembunyikan atau menampilkan layer langsung dengan fitur bawaan Chart.js, lalu ganti skala ke Proporsi 100% atau mode Platform OS."
> 3. *(Plat 03 Multi-Line):* "Klik chip RPG untuk menambah garis genre, ganti metrik ke Pangsa dari total (%), dan arahkan kursor ke satu genre untuk mengisolasi garisnya."
> 4. *(Plat 04 Heatmap & Bar Chart):* "Di sisi kanan terlihat overlay musiman dan Bar Chart rilis per hari dari Chart.js. Di kiri, klik sel November 2025 untuk membuka modal 8 game nyata lengkap dengan tautan Steam Store, lalu tutup dengan tombol Escape."
> 5. *(Plat 05 Trend Lab & Plat 06 Race):* "Geser slider MA-2 ke 24 bulan: arsiran NaN langsung melebar dan R-squared serta persamaan dihitung ulang real-time di browser. Di bawah ada animasi Genre Race dan tabel pencarian 180 game Steam. Dashboard juga mendukung mode terang dan tampilan HP."

### [08:25 - 09:30] Darrel | Slide 8 (Kesimpulan & Deklarasi AI)
> "Sebagai penutup, enam insight utama merangkum akselerasi tiga rezim Steam, dampak pembersihan Playtest, dominasi Indie dan harga terjangkau, pola musiman ganda, serta keunggulan model polinomial atas eksponensial. Keterbatasan utama adalah harga berupa snapshot toko dan 309 outlier di atas $100; pengembangan selanjutnya dapat menambah dekomposisi STL/SARIMA dan data pemain aktif historis. Untuk transparansi akademik, kami mencantumkan seluruh AI yang digunakan (Google Gemini/Antigravity dan Claude) pada lembar deklarasi AI beserta lampiran screenshot asli percakapan. Terima kasih, kami siap menerima pertanyaan."
