# Steam Release Atlas: Tugas Besar UAS Visualisasi Data (CAK4XBB3)

Analisis deret waktu, pemodelan tren, dan web visualisasi interaktif beranimasi berbasis **114.372 game terpublikasi** dari [Steam Games Dataset (FronkonGames)](https://www.kaggle.com/datasets/fronkongames/steam-games-dataset) selama 20 tahun penuh (2006 sampai 2025).

## Anggota Kelompok
| Nama Lengkap | NIM |
|---|---|
| Muhammad Haris Azmi | 103012300044 |
| Adika Ghivan Pratama | 103012300212 |
| Raihan Muhammad Althaf Husen | 103012300139 |
| Darrel Saverio | 103012300426 |

## Deploy ke Vercel (Siap Pakai)
Folder root sudah dilengkapi `index.html`, `styles.css`, `app.js`, `data/*.json` (~452 KB total), `vercel.json`, dan `.vercelignore` (file mentah, PDF, PPTX, serta notebook tidak ikut ter-upload ke Vercel).

1. Push folder ini ke repository GitHub baru (file besar di `data_raw/` otomatis dikecualikan oleh `.gitignore`).
2. Buka [vercel.com/new](https://vercel.com/new), impor repository tersebut.
3. Biarkan **Framework Preset** = `Other` dan **Output Directory** = kosong (root), lalu klik **Deploy**.
4. Atau langsung dari terminal: `npx vercel --prod`.
5. Setelah URL Vercel terbit, perbarui placeholder `[ISI_URL_VERCEL_SETELAH_DEPLOY]` pada notebook, laporan, dan slide jika diperlukan.

## Daftar Deliverable Sesuai Panduan
| Komponen | Lokasi File |
|---|---|
| Web Interaktif & Animasi (Vercel) | `index.html`, `styles.css`, `app.js`, `data/*.json`, `vercel.json` |
| Jupyter Notebook (`Run All` lolos) | `notebook/Tugas_Besar_UAS_Visdat_Steam.ipynb` |
| Laporan Singkat (5 halaman PDF) | `report/Laporan_Tugas_Besar_UAS_Visdat.pdf` |
| Slide Presentasi (10 slide) | `slides/Presentasi_Tugas_Besar_UAS_Visdat.pptx` (dan `.pdf`) |
| Naskah Video Presentasi (9:30) | `docs/Script_Video_Presentasi.md` |
| Deklarasi Penggunaan AI (MD & PDF) | `docs/DEKLARASI_AI.md` & `report/Deklarasi_Penggunaan_AI.pdf` |
| Animasi Standalone (GIF & MP4) | `figures/steam_timeline_animation.gif` & `.mp4` |
| Spesifikasi Desain (Antislop) | `DESIGN.md` |

## Menjalankan Web Secara Lokal
```powershell
python -m http.server 8000
```
Lalu buka `http://localhost:8000` di browser.

## Reproduksibilitas Data & Skrip
Seluruh angka dan grafik dihasilkan langsung dari data publik resmi (`data/train-00000-of-00001.parquet` pada [mirror Hugging Face FronkonGames](https://huggingface.co/datasets/FronkonGames/steam-games-dataset)):
- `scripts/process_steam_data.py`: pembersihan 124.146 entri mentah menjadi 114.372 rilis penuh (2006 sampai 2025) beserta ekspor CSV/JSON.
- `scripts/generate_figures.py`: pembuatan seluruh grafik statis PNG dan animasi GIF/MP4.
- `scripts/build_notebook.py`: pembangunan dan eksekusi penuh `.ipynb` via `nbclient`.
- `scripts/generate_pdfs.py`: ekspor PDF laporan (5 halaman) dan PDF deklarasi AI via Chrome headless.
- `scripts/generate_slides.py`: pembuatan dek 10 slide PPTX.
- `scripts/verify_webapp.py`: pengujian click-through Chrome CDP, aksesibilitas dasar, dan tangkapan layar lintas ukuran layar.

> **Catatan Screenshot AI:** Sesuai ketentuan Bagian 6 pada `Midterm Project.pdf`, lampirkan tangkapan layar asli percakapan AI Anda sebagai `Screenshot_AI_103012300044.png` / `.pdf` saat pengumpulan akhir.
