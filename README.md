# Final Project Data Wrangling: Hotel Booking Demand

**Mata Kuliah:** Teknik Sampling dan Data Wrangling  
**Program Studi:** S1 Sains Data, Institut Teknologi Sepuluh Nopember (ITS)  
**Kaggle Notebook:** [FP TSDW — Hotel Booking Data Wrangling](https://www.kaggle.com/code/adliifarrashibban/fp-tsdw)

---

## 1. Tujuan Proyek

Proyek ini membangun alur kerja *data wrangling* yang terstruktur dan *reproducible* untuk mengolah data pemesanan hotel mentah menjadi data siap analisis. Fokus utama proyek adalah mengidentifikasi masalah kualitas data secara sistematis, membandingkan strategi preprocessing secara berbasis bukti, memvalidasi hasil secara otomatis, dan menjawab tiga pertanyaan analitis:

1. **Apakah kesimpulan berubah setelah data dibersihkan?** Secara spesifik, apakah jumlah booking, cancel rate, rata-rata ADR tiap hotel, market segment terbanyak, distribution channel terbanyak, dan bulan paling ramai tiap hotel berbeda antara data mentah, data bersih, dan data bersih tanpa baris ber-flag (`tanpa_ortu` dan `Jumlah_adult_tidak_wajar`)?
2. **Segmen pasar atau kanal distribusi mana yang paling banyak menghasilkan booking?** Secara spesifik, `market_segment` dan `distribution_channel` mana yang paling banyak menghasilkan booking, serta apakah cancel rate dan pendapatan terealisasinya sebanding dengan jumlah booking?
3. **Pada bulan apa hotel ramai dan bagaimana pola di antara keduanya?** Secara spesifik, pada bulan apa City Hotel dan Resort Hotel paling ramai berdasarkan rata-rata jumlah booking per tahun, dan bagaimana perbandingan pola bulanan jumlah booking, ADR, dan cancel rate kedua hotel?

---

## 2. Deskripsi Dataset

Dataset diambil dari repositori [Final Project Dataset Repository (Hotel Bookings Data)](https://github.com/neni1705/FinalProject_DataWrangling-DS-ITS/tree/488de37a5a559275194d62baa48812ce69d2307c/Dataset). File mentah disimpan utuh tanpa diubah di folder `data/raw/`:

- `data/raw/hotels.csv` — 119.390 baris, 32 kolom (gabungan City Hotel dan Resort Hotel, Juli 2015 – Agustus 2017).
- `data/raw/H1.csv` — 40.060 baris, 31 kolom (Resort Hotel).
- `data/raw/H2.csv` — 79.330 baris, 31 kolom (City Hotel).

Pada Task A dibuktikan secara terprogram bahwa gabungan `H1.csv` dan `H2.csv` identik dengan `hotels.csv` (tanpa kolom `hotel`), sehingga seluruh proses cleaning dan analisis menggunakan `hotels.csv`. Kamus data (*data dictionary*) dan log masalah kualitas (*quality issue log*) disusun terpisah dalam bentuk file Excel oleh tim.

---

## 3. Struktur Repositori

```text
final-project-data-wrangling/
├── data/
│   ├── raw/                        # Dataset asli (tidak diubah)
│   ├── interim/                    # hotel_bersih.csv (hasil cleaning C1-C2)
│   └── processed/                  # hotel_processed.csv & tabel_bulanan.csv
├── notebooks/
│   ├── 01_data_understanding.ipynb
│   ├── 02_quality_assessment.ipynb
│   ├── 03_cleaning_transformation.ipynb
│   ├── 04_validation_eda.ipynb
│   └── 05_kaggle_publication.ipynb
├── src/
│   ├── cleaning.py                 # Fungsi load, cek H1+H2, dan cleaning
│   ├── transformation.py           # Fungsi fitur, subset, agregasi, integrasi, metrik
│   └── validation.py               # Fungsi indikator kualitas & 5 cek PASS/FAIL
├── reports/
│   └── final_report.md             # Laporan akhir (dokumen Excel seperti data dictionary & issue log disiapkan terpisah oleh tim)
├── figures/                        # Visualisasi Task B dan Task E
├── run_pipeline.py                 # Menjalankan pipeline end-to-end
├── requirements.txt
├── README.md
└── .gitignore
```

---

## 4. Ringkasan Metodologi

1. **Task A (Data Understanding):** Inspeksi skema, pembuktian kesamaan `H1 + H2 = hotels.csv`, dan perumusan 3 pertanyaan analitis (kamus data dan diagram alur disusun terpisah oleh tim).
2. **Task B (Data Quality Assessment):** Evaluasi 7 kategori masalah kualitas data (missing value, duplikat, nilai tidak valid, outlier IQR, baris mencurigakan, kategori tidak konsisten, tipe data & struktur) dan perhitungan 6 indikator kualitas data.
3. **Task C (Cleaning, Transformation, Integration, & Sensitivity Analysis):**
   - Perbandingan imputasi mean vs median pada `children` (dipilih median = 0 karena jumlah anak bersifat diskrit/bilangan bulat).
   - Perbaikan tipe data (`children`, `agent`, `company`, `reservation_status_date`), pelabelan NA (`Tanpa agen`, `Tanpa company`, `Unknown`), penghapusan 58 data hampa & 1 outlier `adr = 5400`, imputasi 1 `adr < 0` dengan median kelompok, flagging `tanpa_ortu` & `Jumlah_adult_tidak_wajar`, dan standarisasi `CN -> CHN` serta `meal Undefined -> SC`.
   - 4 transformasi (`total_nights`/`pendapatan`, `arrival_date`, subset `df_realized`/`df_analisis`, agregasi segmen & kanal) dan integrasi `tabel_booking + tabel_tarif` -> `tabel_bulanan`.
   - *Sensitivity analysis* membandingkan Skenario Dasar (duplikat dipertahankan) vs Skenario Alternatif (31.990 duplikat persis dihapus).
4. **Task D (Validation & Reproducibility):** 5 validasi otomatis PASS/FAIL dan tabel perbandingan kualitas data sebelum vs sesudah preprocessing.
5. **Task E (EDA & Interpretation):** 4 visualisasi, 4 tabel ringkasan, 3 temuan berbasis bukti, serta diskusi pengaruh preprocessing dan potensi bias.

---

## 5. Temuan Utama

- **Validasi & kualitas data:** seluruh 5 pengecekan validasi berstatus **PASS**; ketepatan tipe data naik dari 0% menjadi 100% dan kelengkapan menjadi 100%.
- **Pengaruh pembersihan data:** pembersihan dasar dan pengeluaran baris ber-flag hampir tidak mengubah kesimpulan utama (cancel rate tetap ~37,05%, segmen terbanyak `Online TA`, bulan ramai tetap Mei untuk City Hotel dan April untuk Resort Hotel). Namun, menghapus duplikat persis menurunkan cancel rate hampir 10 poin persen (37,06% -> 27,51%), menukar peringkat `Groups` vs `Direct`, dan menggeser bulan ramai Resort Hotel dari April ke Agustus.
- **Segmen pasar & kanal distribusi:** `Online TA` (47,30% booking; 52,75% pendapatan) dan kanal `TA/TO` (81,98% booking; 80,05% pendapatan) paling dominan. `Groups` memiliki cancel rate tertinggi (61,07%), sehingga pendapatan terealisasinya (1,87 juta) kurang dari setengah pendapatan `Direct` (4,10 juta; cancel rate 15,35%).
- **Pola musiman:** berdasarkan rata-rata booking per tahun, City Hotel paling ramai pada **Mei** (4.114,5/tahun) dengan ADR relatif stabil (81–120), sedangkan Resort Hotel paling ramai pada **April** (1.804,5/tahun) dengan lonjakan ADR tajam pada musim panas hingga **180,7 di Agustus**.

Laporan lengkap dapat dibaca di [`reports/final_report.md`](reports/final_report.md).

---

## 6. Cara Menjalankan Ulang (Reproducibility)

Pastikan Python 3.10+ sudah terpasang, lalu jalankan perintah berikut dari folder utama repositori:

```bash
pip install -r requirements.txt
python run_pipeline.py
```

Perintah `python run_pipeline.py` akan membaca file mentah dari `data/raw/`, menjalankan seluruh proses cleaning, transformasi, integrasi, dan validasi, lalu menyimpan hasil data olahan ke `data/interim/` dan `data/processed/`.

Notebook di folder `notebooks/` (`01` sampai `05`) memakai path dataset Kaggle (`/kaggle/input/datasets/adliifarrashibban/hotels/`) agar bisa langsung dijalankan di Kaggle. Untuk menjalankan ulang secara lokal dari repositori dengan *relative path*, gunakan `python run_pipeline.py`.

---

## 7. Kontribusi Anggota

> Catatan: Lengkapi nama, NRP, dan rincian kontribusi masing-masing anggota sebelum pengumpulan final, sesuai dengan riwayat commit GitHub.

| Anggota | NRP | Peran dan Kontribusi Utama |
|---|---|---|
| Anggota 1 (Adlii Farras) | *(isi NRP)* | Task A (Data Understanding & Asumsi H1+H2), Task B (Quality Assessment & Issue Log), Task C1–C2 (Cleaning & Standardization), Task D (Validation), publikasi Kaggle & GitHub |
| Anggota 2 *(isi Nama)* | *(isi NRP)* | Task B (Indikator Kualitas Data), Task C3–C5 (Transformation, Integration, Sensitivity Analysis), Task E (EDA & Visualisasi), Task F (Dokumentasi, Laporan Akhir, & Slide Presentasi) |

---

## 8. Pengungkapan Penggunaan AI (*AI Disclosure*)

Dalam pengerjaan proyek ini, alat bantu berbasis AI digunakan sebagai referensi untuk merapikan struktur repositori, memverifikasi konsistensi logika validasi dan eksperimen imputasi, serta membantu penyusunan dokumentasi dan format laporan. Seluruh kode, keputusan metodologis, angka hasil analisis, dan interpretasi telah diperiksa, dijalankan ulang, dan dipahami oleh kedua anggota kelompok.
