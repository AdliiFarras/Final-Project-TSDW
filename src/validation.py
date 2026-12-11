# validation.py
# kumpulan fungsi untuk Task B (indikator kualitas data) dan Task D (validasi otomatis)
# logika di file ini sama dengan yang ada di notebook 02 dan 04

import numpy as np
import pandas as pd

from cleaning import cek_h1_h2_sama_dengan_hotel

KOLOM_WAJIB = ['hotel', 'is_canceled', 'lead_time', 'arrival_date_year',
               'arrival_date_month', 'arrival_date_week_number',
               'arrival_date_day_of_month', 'stays_in_weekend_nights',
               'stays_in_week_nights', 'adults', 'children', 'babies', 'meal',
               'country', 'market_segment', 'distribution_channel',
               'is_repeated_guest', 'previous_cancellations',
               'previous_bookings_not_canceled', 'reserved_room_type',
               'assigned_room_type', 'booking_changes', 'deposit_type', 'agent',
               'company', 'days_in_waiting_list', 'customer_type', 'adr',
               'required_car_parking_spaces', 'total_of_special_requests',
               'reservation_status', 'reservation_status_date']


def hitung_indikator(df):
    n_baris = len(df)
    hasil = []

    # langkah 1: kelengkapan (agent & company dikeluarkan karena kosongnya berarti 'tidak ada')
    kolom_cek = []
    for c in df.columns:
        if c not in ['agent', 'company']:
            kolom_cek.append(c)
    n_kosong = 0
    for c in kolom_cek:
        n_kosong = n_kosong + int(df[c].isna().sum())
        if not pd.api.types.is_numeric_dtype(df[c]):
            n_kosong = n_kosong + int((df[c].dropna().astype(str).str.strip() == 'NULL').sum())
    n_sel = n_baris * len(kolom_cek)
    hasil.append(['Kelengkapan', round((1 - n_kosong / n_sel) * 100, 3), n_kosong, 'sel kosong'])

    # langkah 2: keunikan (baris duplikat persis, hanya dari kolom asli)
    kolom_asli = [c for c in KOLOM_WAJIB if c in df.columns]
    n_dup = int(df.duplicated(subset=kolom_asli).sum())
    hasil.append(['Keunikan', round((1 - n_dup / n_baris) * 100, 3), n_dup, 'baris duplikat'])

    # langkah 3: validitas aturan domain
    total_tamu = df['adults'] + df['children'].fillna(0) + df['babies']
    total_malam = df['stays_in_weekend_nights'] + df['stays_in_week_nights']
    tidak_valid = (df['adr'] < 0) | (total_tamu == 0) | (total_malam == 0)
    hasil.append(['Validitas aturan domain', round((1 - tidak_valid.sum() / n_baris) * 100, 3),
                  int(tidak_valid.sum()), 'baris'])

    # langkah 4: konsistensi antar kolom
    status = df['reservation_status'].astype(str).str.strip()
    beda_status = ((df['is_canceled'] == 0) & (status != 'Check-Out')) | ((df['is_canceled'] == 1) & (status == 'Check-Out'))
    riwayat = df['previous_cancellations'] + df['previous_bookings_not_canceled']
    beda_tamu = (riwayat > 0) & (df['is_repeated_guest'] == 0)
    tidak_konsisten = beda_status | beda_tamu
    hasil.append(['Konsistensi antar kolom', round((1 - tidak_konsisten.sum() / n_baris) * 100, 3),
                  int(tidak_konsisten.sum()), 'baris'])

    # langkah 5: kebersihan kategori kunci (market segment, distribution channel, country, meal)
    ms = df['market_segment'].astype(str).str.strip()
    dc = df['distribution_channel'].astype(str).str.strip()
    tidak_standar = (ms == 'Undefined') | (dc == 'Undefined') | (df['country'] == 'CN') | (df['meal'] == 'Undefined')
    hasil.append(['Kebersihan kategori kunci', round((1 - tidak_standar.sum() / n_baris) * 100, 3),
                  int(tidak_standar.sum()), 'baris tidak standar'])

    # langkah 6: ketepatan tipe data (4 kolom yang diperiksa)
    tipe_salah = 0
    if not pd.api.types.is_datetime64_any_dtype(df['reservation_status_date']):
        tipe_salah = tipe_salah + 1
    if not pd.api.types.is_integer_dtype(df['children']):
        tipe_salah = tipe_salah + 1
    for c in ['agent', 'company']:
        if pd.api.types.is_numeric_dtype(df[c]):
            tipe_salah = tipe_salah + 1
    hasil.append(['Ketepatan tipe data', round((1 - tipe_salah / 4) * 100, 3), tipe_salah, 'kolom dari 4 yang diperiksa'])

    return pd.DataFrame(hasil, columns=['indikator', 'nilai_persen', 'jumlah_masalah', 'satuan_masalah'])


def validation(raw, clean, h1, h2):
    print("Memeriksa Kolom yang dibutuhkan")
    missing = [c for c in KOLOM_WAJIB if c not in clean.columns]
    if len(missing) == 0:
        print("PASS | Kolom yang dibutuhkan ada semua di data bersih")
    else:
        print(f"FAIL | terdapat {len(missing)} kolom yang tidak ada pada data bersih, yakni kolom {missing}")

    print("\nMemeriksa Tipe data")
    if (pd.api.types.is_string_dtype(clean["agent"])
        and pd.api.types.is_string_dtype(clean["company"])
        and pd.api.types.is_datetime64_any_dtype(clean["reservation_status_date"])
        and pd.api.types.is_integer_dtype(clean["children"])):
        print("PASS | tipe data sudah sesuai")
    else:
        print("FAIL | tipe data belum sesuai")

    print("\nMemeriksa kesesuaian nilai data")
    is_valid = (
        (clean['adr'] >= 0).all() and
        (clean['adr'] < 5400).all() and
        (clean['lead_time'] >= 0).all() and
        clean['is_canceled'].isin([0, 1]).all() and
        clean['children'].notna().all() and
        (clean.isna().sum().sum() == 0) and
        clean['arrival_date_day_of_month'].between(1, 31).all()
    )
    if is_valid:
        print("PASS | Nilai data sudah valid dan tidak ada missing value")
    else:
        print("FAIL | Nilai data belum valid")

    print("\nMemeriksa Konsistensi data")
    tanpa_ortu_valid = (clean['tanpa_ortu'] == ((clean['adults'] < 1) & ((clean['children'] > 0) | (clean['babies'] > 0)))).all()
    adult_wajar_valid = (clean['Jumlah_adult_tidak_wajar'] == (clean['adults'] > 10)).all()
    nights_valid = True
    pendapatan_valid = True
    if "total_nights" in clean.columns:
        nights_valid = (clean['total_nights'] == clean['stays_in_week_nights'] + clean['stays_in_weekend_nights']).all()
        pendapatan_valid = (clean.loc[clean['is_canceled'] == 1, 'pendapatan'] == 0).all()
    if tanpa_ortu_valid and adult_wajar_valid and nights_valid and pendapatan_valid:
        print("PASS | Variabel turunan sudah konsisten")
    else:
        print("FAIL | Variabel turunan tidak konsisten")

    print("\nMemeriksa Standarisasi kategori")
    sisa = int((clean["country"] == "CN").sum() + (clean["meal"] == "Undefined").sum())
    if sisa == 0:
        print("PASS | Kategori country dan meal sudah distandarisasi")
    else:
        print("FAIL | Masih ada kategori yang belum distandarisasi")

    print("\nMemeriksa Struktur penggabungan (H1 & H2)")
    if cek_h1_h2_sama_dengan_hotel(raw, h1, h2):
        print("PASS | Isi data gabungan H1 + H2 sama persis dengan raw")
    else:
        print("FAIL | Terdapat perbedaan isi antara gabungan H1 + H2 dan raw")


def cek_integrasi(tabel_bulanan, tabel_booking, df):
    kunci = ["hotel", "arrival_date_year", "arrival_month_num"]
    hasil = []
    hasil.append(["Kunci hotel-tahun-bulan unik", tabel_bulanan.duplicated(kunci).sum() == 0])
    hasil.append(["Jumlah baris sama dengan tabel booking", len(tabel_bulanan) == len(tabel_booking)])
    hasil.append(["Total n_booking sama dengan jumlah baris df", tabel_bulanan["n_booking"].sum() == len(df)])
    hasil.append(["n_booking = n_batal + n_menginap di semua baris",
                  (tabel_bulanan["n_booking"] == tabel_bulanan["n_batal"] + tabel_bulanan["n_menginap"]).all()])
    for nama, kondisi in hasil:
        print("PASS |" if kondisi else "FAIL |", nama)
    return hasil


def perbandingan(raw, clean):
    tamu_raw = raw['adults'] + raw['children'].fillna(0) + raw['babies']
    tamu_clean = clean['adults'] + clean['children'].fillna(0) + clean['babies']
    aspek = [
        ["Total Baris (Rows)", f"{len(raw):,}", f"{len(clean):,}", f"{len(clean) - len(raw):+,} baris"],
        ["Total Kolom (Columns)", f"{raw.shape[1]} kolom", f"{clean.shape[1]} kolom",
         f"{clean.shape[1] - raw.shape[1]:+d} kolom (fitur/flag baru)"],
        ["Total Missing Values (NaN)", f"{raw.isna().sum().sum():,}", f"{clean.isna().sum().sum():,}",
         f"{clean.isna().sum().sum() - raw.isna().sum().sum():+,}"],
        ["Tarif Kamar Negatif (adr < 0)", f"{(raw['adr'] < 0).sum()} baris", f"{(clean['adr'] < 0).sum()} baris",
         "Teratasi" if (clean['adr'] < 0).sum() == 0 else "Masih ada"],
        ["Outlier Ekstrem (adr = 5400)", f"{(raw['adr'] == 5400).sum()} baris", f"{(clean['adr'] == 5400).sum()} baris",
         "Teratasi" if (clean['adr'] == 5400).sum() == 0 else "Masih ada"],
        ["Pesanan Tanpa Tamu (Total Tamu = 0)", f"{(tamu_raw == 0).sum()} baris", f"{(tamu_clean == 0).sum()} baris",
         "Berkurang, sisanya bukan Check-Out tanpa malam (dibiarkan)"],
        ["Kategori Tidak Standar (CN, meal Undefined)",
         f"{(raw['country'] == 'CN').sum() + (raw['meal'] == 'Undefined').sum()} baris",
         f"{(clean['country'] == 'CN').sum() + (clean['meal'] == 'Undefined').sum()} baris", "Distandarkan"],
        ["Tipe Data Kolom ID (agent & company)", f"{raw['agent'].dtype} / {raw['company'].dtype}",
         f"{clean['agent'].dtype} / {clean['company'].dtype}", "Sesuai (Teks/String)"],
        ["Tipe Data Tanggal (reservation_status_date)", str(raw['reservation_status_date'].dtype),
         str(clean['reservation_status_date'].dtype), "Sesuai (Datetime)"],
    ]
    return pd.DataFrame(aspek, columns=["Aspek Kualitas Data", "Before (Raw)", "After (Clean)", "Perubahan / Selisih"])
