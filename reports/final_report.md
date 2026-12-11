# Laporan Akhir Final Project Data Wrangling
## Advanced Data Wrangling: Analisis Pemesanan Hotel (Hotel Booking Demand)

**Mata Kuliah:** Teknik Sampling dan Data Wrangling  
**Program Studi:** S1 Sains Data, Institut Teknologi Sepuluh Nopember (ITS)  
**Dataset:** Hotel Bookings Data (`hotels.csv`, `H1.csv`, `H2.csv`)

---

## 1. Pendahuluan dan Pemahaman Data (Task A)

Dataset yang digunakan berasal dari repositori *Final Project Data Wrangling DS ITS* (Hotel Bookings Data), yang terdiri dari tiga file CSV:

| File | Jumlah Baris | Jumlah Kolom | Keterangan |
|---|---:|---:|---|
| `hotels.csv` | 119.390 | 32 | Gabungan seluruh booking City Hotel dan Resort Hotel |
| `H1.csv` | 40.060 | 31 | Booking Resort Hotel (kolom PascalCase, teks `'NULL'`) |
| `H2.csv` | 79.330 | 31 | Booking City Hotel (kolom PascalCase, teks `'NULL'`) |

1. **Unit observasi:** satu baris mewakili satu transaksi pemesanan kamar hotel dengan rentang tanggal kedatangan 1 Juli 2015 sampai 31 Agustus 2017 (26 bulan).
2. **Identifier:** dataset tidak memiliki `Booking ID`. Kolom `agent` dan `company` hanya mencatat ID agen perjalanan dan perusahaan pemesan.
3. **Hubungan antar tabel:** melalui penyelarasan nama kolom, pembersihan spasi/string `'NULL'`, penyamaan tipe data, dan pengurutan baris, terbukti secara terprogram bahwa gabungan `H1.csv + H2.csv` identik 100% dengan `hotels.csv` (tanpa kolom `hotel`). Karena itu pengolahan selanjutnya menggunakan `hotels.csv`, sementara file mentah tetap disimpan utuh di `data/raw/`.
4. **Diagram alur & kamus data:** diagram alur pengolahan tersimpan pada `figures/workflow_diagram.png`, sedangkan kamus data (*data dictionary*) disusun secara terpisah oleh tim dalam bentuk Excel.

### Pertanyaan Analitis
1. **Pengaruh pembersihan data:** apakah jumlah booking, cancel rate, rata-rata ADR tiap hotel, market segment terbanyak, distribution channel terbanyak, dan bulan paling ramai tiap hotel berubah antara data mentah, data bersih, dan data bersih tanpa baris yang ditandai mencurigakan (`tanpa_ortu` dan `Jumlah_adult_tidak_wajar`)?
2. **Segmen pasar dan kanal distribusi:** `market_segment` dan `distribution_channel` mana yang menghasilkan jumlah booking terbanyak pada periode Juli 2015 sampai Agustus 2017, serta apakah cancel rate dan pendapatan terealisasinya sebanding dengan volumenya?
3. **Pola musiman kedua hotel:** pada bulan apa City Hotel dan Resort Hotel paling ramai berdasarkan rata-rata jumlah booking per tahun, dan bagaimana perbandingan pola bulanan jumlah booking, rata-rata ADR, dan cancel rate antara kedua hotel?

---

## 2. Evaluasi Kualitas Data (Task B)

Pemeriksaan dilakukan pada 7 kategori masalah kualitas data (rincian logbook/issue log disusun terpisah dalam bentuk Excel oleh tim):

1. **Missing values:** ditemukan pada `company` (112.593 baris / 94,31%), `agent` (16.340 baris / 13,69%), `country` (488 baris / 0,41%), dan `children` (4 baris / 0,003%). Pemeriksaan pola per segmen pasar menunjukkan NA pada `company` dan `agent` bukan kesalahan input, melainkan menandakan pemesanan individu atau tanpa agen pihak ketiga.
2. **Duplicate records:** terdapat 31.994 baris duplikat persis (~26,80%), paling tinggi pada segmen `Groups` dan `Offline TA/TO`. Karena tidak ada Booking ID, baris identik bisa berasal dari pemesanan rombongan yang memesan banyak kamar dengan rincian sama.
3. **Invalid values:** terdapat 1 baris dengan `adr = -6,38` (seharusnya `>= 0`) dan 58 baris data "hampa" (total tamu = 0, total malam = 0, `adr = 0`, tetapi status `Check-Out`).
4. **Outliers:** metode IQR (1,5 x IQR) mendeteksi 3.005 outlier pada `lead_time` dan 3.793 pada `adr`. Sebagian besar merupakan nilai valid tetapi tidak biasa (booking jauh hari atau tarif musim ramai), kecuali 1 baris `adr = 5400` (lebih dari 10 kali nilai tertinggi berikutnya yaitu 510, untuk 2 dewasa selama 1 malam) yang dianggap kesalahan input.
5. **Suspicious records:** terdapat 223 baris dengan `adults = 0` tetapi memiliki `children`/`babies > 0`, serta 12 baris dengan `adults > 10` (semuanya berstatus batal dengan `adr = 0`).
6. **Inconsistent categories:** kode negara China terpecah menjadi `CN` (1.279 baris) dan `CHN` (999 baris); paket makan tanpa makan terpecah menjadi `Undefined` (1.169 baris) dan `SC` (10.650 baris); serta sedikit nilai `Undefined` pada `market_segment` (2 baris) dan `distribution_channel` (5 baris).
7. **Incorrect data types & structural issues:** `children` bertipe `float64` (seharusnya integer), `agent` dan `company` bertipe `float64` (seharusnya string ID), dan `reservation_status_date` bertipe teks (seharusnya datetime). Pada `H1.csv`/`H2.csv` terdapat masalah struktur berupa nama kolom PascalCase dan teks `'NULL'`, yang sudah teratasi dengan menggunakan `hotels.csv`.

---

## 3. Pembersihan, Transformasi, Integrasi, dan Sensitivity Analysis (Task C)

### C1. Perbandingan Strategi Missing Data (`children`)
Dengan asumsi MCAR pada 4 nilai kosong `children`, dilakukan perbandingan imputasi **median (0)** dan **mean (0,1039)** disertai eksperimen terkontrol (menyembunyikan 5% data secara acak dengan `random_state=42`):
- **Median:** menghasilkan bilangan bulat (`0`), MAE lebih kecil, dan persentase tepat jauh lebih tinggi.
- **Mean:** menghasilkan bilangan pecahan (`0,1039` anak) yang tidak realistis untuk variabel diskrit dan 0% tepat.
- **Keputusan:** menggunakan **median (0)**.

### C2. Cleaning dan Standardisasi
- Memperbaiki tipe data: `children` -> `int`, `agent` & `company` -> `Int64` lalu `string`, `reservation_status_date` -> `datetime`.
- Pelabelan NA: `agent` -> `"Tanpa agen"`, `company` -> `"Tanpa company"`, `country` -> `"Unknown"`.
- Menghapus 58 baris data "hampa" dan 1 baris outlier ekstrem `adr = 5400` (total 59 baris dihapus: 119.390 -> 119.331 baris).
- Mengganti 1 nilai `adr < 0` dengan median `adr > 0` pada kelompok `(hotel, arrival_date_year, arrival_date_month, market_segment)`.
- Menandai (tidak menghapus) baris mencurigakan dengan kolom boolean `tanpa_ortu` (223 baris) dan `Jumlah_adult_tidak_wajar` (12 baris).
- Standarisasi kategori: `country` `"CN" -> "CHN"`, `meal` `"Undefined" -> "SC"`.

### C3 & C4. Transformasi dan Integrasi Data
Empat transformasi utama yang diterapkan:
1. **Feature construction:** `total_nights` (`stays_in_week_nights + stays_in_weekend_nights`) dan `pendapatan` (`adr x total_nights` untuk `is_canceled == 0`, bernilai `0` jika batal).
2. **Date/time transformation:** `arrival_month_num` (1–12) dan `arrival_date` (datetime). Ditemukan bahwa Juli dan Agustus mencakup 3 tahun (2015–2017) sedangkan bulan lainnya 2 tahun.
3. **Filtering & subsetting:** `df_realized` (hanya `is_canceled == 0`) dan `df_analisis` (mengeluarkan baris ber-flag `tanpa_ortu` dan `Jumlah_adult_tidak_wajar`).
4. **Grouping, aggregation, & sorting:** tabel ringkasan per `market_segment` dan `distribution_channel` diurutkan berdasarkan jumlah booking.

Untuk **Data Integration (C4)**, karena `hotels.csv` adalah tabel tunggal, dibentuk dua tabel turunan (`tabel_booking` dari seluruh data dan `tabel_tarif` dari `df_realized`) lalu digabung dengan *left join* (`validate="one_to_one"`) berdasarkan kunci `(hotel, arrival_date_year, arrival_month_num)` menjadi `data/processed/tabel_bulanan.csv`. Seluruh 4 cek integrasi berstatus **PASS**.

### C5. Sensitivity Analysis (Duplikat Dipertahankan vs Dihapus)
Perbandingan antara **Skenario Dasar** (119.331 baris, duplikat dipertahankan) dan **Skenario Alternatif** (87.341 baris, 31.990 duplikat persis dihapus):
- **Robust (tidak berubah):** `Online TA` tetap segmen terbanyak (47,30% -> 59,07%), `TA/TO` tetap kanal terbanyak (81,98% -> 79,11%), dan bulan ramai City Hotel tetap **Mei**.
- **Berubah substansial:** cancel rate turun dari **37,06% menjadi 27,51%** (-9,55 poin persen), terutama karena cancel rate `Groups` turun dari 61,07% menjadi 27,04% dan `Offline TA/TO` dari 34,33% menjadi 14,86%. Peringkat `Groups` dan `Direct` bertukar, rata-rata ADR naik (+5,69 di City Hotel; +4,07 di Resort Hotel), dan bulan paling ramai Resort Hotel bergeser dari **April** menjadi **Agustus**.

---

## 4. Validasi Otomatis dan Perbandingan Sebelum-Sesudah (Task D)

Seluruh **8 pengecekan otomatis** pada `src/validation.py` dan notebook 04 menghasilkan status **PASS**: kelengkapan 32 kolom wajib, ketepatan tipe data, validitas batasan domain, 0 missing value, standarisasi kategori, konsistensi variabel turunan, kesamaan gabungan `H1 + H2` dengan `hotels.csv`, serta pengurangan baris tepat 59 baris.

Perbandingan 6 indikator kualitas data sebelum dan sesudah preprocessing:

| Indikator | Sebelum (%) | Sesudah (%) | Selisih | Catatan |
|---|---:|---:|---:|---|
| Kelengkapan | 99,986 | 100,000 | +0,014 | 492 sel kosong teratasi |
| Keunikan | 73,202 | 73,192 | -0,010 | Duplikat persis sengaja dipertahankan |
| Validitas aturan domain | 99,308 | 99,357 | +0,049 | 58 data hampa & 1 adr < 0 teratasi |
| Konsistensi antar kolom | 94,776 | 94,773 | -0,003 | Selisih `is_repeated_guest` dibiarkan |
| Kebersihan kategori kunci | 97,953 | 99,996 | +2,043 | `CN` & `meal Undefined` distandarkan (sisa 5 baris Undefined) |
| Ketepatan tipe data | 0,000 | 100,000 | +100,000 | 4 kolom diperbaiki tipe datanya |

---

## 5. Hasil Analisis Eksploratif dan Interpretasi (Task E)

### Temuan 1 — Pengaruh Pembersihan Data (Menjawab Pertanyaan 1)
Antara data mentah (119.390 baris), data bersih (119.331 baris), dan data bersih tanpa flag (119.096 baris), **kesimpulan utama tidak berubah**: cancel rate tetap ~37,05%, rata-rata ADR City Hotel ~105,3 dan Resort Hotel ~95,0, segmen terbanyak tetap `Online TA` (~47,3%), kanal terbanyak tetap `TA/TO` (~82,0%), dan bulan ramai tetap Mei (City) serta April (Resort). Sebaliknya, keputusan menghapus atau mempertahankan duplikat persis sangat mengubah angka cancel rate dan peringkat segmen (lihat `figures/eda_01_pengaruh_preprocessing.png`).

### Temuan 2 — Dominasi Segmen Pasar dan Kanal Distribusi (Menjawab Pertanyaan 2)
Ringkasan hasil agregasi `market_segment` dan `distribution_channel` (lihat `figures/eda_02_market_segment.png` dan `figures/eda_03_distribution_channel.png`):
- **`Online TA`** menjadi segmen pasar terbesar dengan **56.447 booking (47,30%)** dan **13,71 juta (52,75%)** pendapatan terealisasi (cancel rate 36,74%).
- **`Groups`** berada di peringkat 3 volume (19.807 booking / 16,60%) tetapi memiliki cancel rate tertinggi (**61,07%**), sehingga pendapatan terealisasinya hanya 1,87 juta (7,19%). Sebaliknya, **`Direct`** (peringkat 4 volume, 12.603 booking / 10,56%) memiliki cancel rate rendah (**15,35%**) dan menyumbang **4,10 juta (15,77%)** pendapatan — lebih dari dua kali lipat `Groups`.
- **`TA/TO`** mendominasi kanal distribusi dengan **97.823 booking (81,98%)** dan **80,05%** pendapatan terealisasi, namun juga mencatat cancel rate tertinggi (**41,04%**) dibanding `Direct` (17,47%) dan `Corporate` (22,10%).

### Temuan 3 — Pola Musiman City Hotel vs Resort Hotel (Menjawab Pertanyaan 3)
Berdasarkan `data/processed/tabel_bulanan.csv` dengan ukuran rata-rata per tahun (lihat `figures/eda_04_pola_bulanan_hotel.png`):
- **City Hotel** paling ramai pada **Mei** (4.114,5 booking/tahun), diikuti Juni (3.945,0) dan Oktober (3.801,5), serta paling sepi pada **Januari** (1.866,5). Rata-rata ADR relatif stabil di kisaran 81–120 (puncak Mei 120,3), dengan cancel rate bulanan berkisar 34,0%–46,2% (rata-rata keseluruhan 41,76%).
- **Resort Hotel** paling ramai pada **April** (1.804,5 booking/tahun), diikuti Mei (1.779,5) dan Oktober (1.777,0), serta paling sepi pada **Januari** (1.096,5). Berbeda jauh dengan City Hotel, ADR Resort Hotel melonjak hampir 4 kali lipat dari musim dingin (**48,2 di Januari**) ke musim panas (**180,7 di Agustus** dan **150,0 di Juli**), dengan cancel rate keseluruhan lebih rendah (27,76%).

---

## 6. Keterbatasan dan Potensi Bias Preprocessing

1. **Tidak adanya Booking ID** menimbulkan trade-off pada 31.990 baris duplikat persis: mempertahankannya berisiko melebih-lebihkan cancel rate `Groups`, sedangkan menghapusnya berisiko membuang pemesanan rombongan yang valid.
2. **Cakupan waktu tidak simetris (26 bulan):** jika perbandingan bulanan memakai jumlah total tanpa dibagi jumlah tahun, Juli dan Agustus akan tampak paling ramai hanya karena muncul 3 kali dalam rentang 2015–2017.
3. **Pelabelan NA & flagging:** pelabelan `country` kosong menjadi `Unknown` (488 baris) tidak memulihkan informasi negara asli. Penandaan 223 baris `tanpa_ortu` dan 12 baris `adults > 10` telah diuji lewat subset `df_analisis` dan terbukti tidak menggeser kesimpulan utama.
4. **Ketidakkonsistenan `is_repeated_guest`:** 6.237 baris memiliki riwayat booking sebelumnya > 0 tetapi tercatat bukan tamu berulang; dibiarkan karena di luar cakupan tiga pertanyaan analitis.

---

## 7. Reproducibility

Seluruh alur kerja berjalan menggunakan *relative path* dari folder utama repositori melalui perintah `python run_pipeline.py` atau dengan menjalankan notebook `01` sampai `04` secara berurutan (atau `05_kaggle_publication.ipynb` secara mandiri).
