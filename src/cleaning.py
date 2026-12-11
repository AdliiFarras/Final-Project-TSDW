# cleaning.py
# kumpulan fungsi untuk Task A (pembuktian H1 + H2 = hotels) dan Task C1-C2 (cleaning)
# logika di file ini sama dengan yang ada di notebook 01 dan 03

import numpy as np
import pandas as pd


def baca_data_mentah(folder):
    # membaca ketiga file csv mentah dari folder yang diberikan
    hotel = pd.read_csv(folder + "hotels.csv")
    h1 = pd.read_csv(folder + "H1.csv")
    h2 = pd.read_csv(folder + "H2.csv")
    return hotel, h1, h2


def cek_h1_h2_sama_dengan_hotel(hotel, h1, h2):
    # hapus kolom hotel pada df hotel agar jumlah kolom sama (31 kolom)
    hh = hotel.drop(columns="hotel")

    # gabungkan h1 dan h2, lalu samakan nama kolomnya dengan hh
    gabungan = pd.concat([h1, h2], ignore_index=True)
    gabungan.columns = hh.columns

    # hapus spasi berlebih di kolom teks dan ubah 'NULL' menjadi NaN
    for col in gabungan.select_dtypes(include=["object", "string"]).columns:
        gabungan[col] = gabungan[col].str.strip().replace("NULL", np.nan)

    # samakan urutan kolom dan tipe data dengan hh
    gabungan = gabungan[hh.columns]
    gabungan = gabungan.astype(hh.dtypes.to_dict())

    # urutkan seluruh baris dan reset index, lalu bandingkan
    hotel_sorted = hh.sort_values(by=list(hh.columns)).reset_index(drop=True)
    gabungan_sorted = gabungan.sort_values(by=list(gabungan.columns)).reset_index(drop=True)
    return hotel_sorted.equals(gabungan_sorted)


def bersihkan_data(hotel):
    # semua langkah cleaning dijalankan berurutan, data mentah tidak diubah
    hotel_bersih = hotel.copy()

    # 1. missing value children diisi median (jumlah anak bersifat diskrit)
    median_children = hotel_bersih["children"].median()
    hotel_bersih.loc[hotel_bersih["children"].isna(), "children"] = median_children

    # 2. memperbaiki tipe data
    hotel_bersih["children"] = hotel_bersih["children"].astype(int)
    mask_agent = hotel_bersih["agent"].isna()
    mask_company = hotel_bersih["company"].isna()
    hotel_bersih["agent"] = hotel_bersih["agent"].astype("Int64").astype("string")
    hotel_bersih["company"] = hotel_bersih["company"].astype("Int64").astype("string")
    hotel_bersih["reservation_status_date"] = pd.to_datetime(hotel_bersih["reservation_status_date"], format="%Y-%m-%d")

    # 3. memberi label pada missing value yang bukan kesalahan input
    hotel_bersih.loc[mask_agent, "agent"] = "Tanpa agen"
    hotel_bersih.loc[mask_company, "company"] = "Tanpa company"
    hotel_bersih.loc[hotel_bersih["country"].isna(), "country"] = "Unknown"

    # 4. menghapus data "hampa" (tanpa tamu, tanpa malam, adr 0, tetapi Check-Out)
    tamu = hotel_bersih["adults"] + hotel_bersih["children"] + hotel_bersih["babies"]
    malam = hotel_bersih["stays_in_week_nights"] + hotel_bersih["stays_in_weekend_nights"]
    hapus = (tamu == 0) & (malam == 0) & (hotel_bersih["reservation_status"] == "Check-Out") & (hotel_bersih["adr"] == 0)
    hotel_bersih = hotel_bersih[~hapus].copy()

    # 5. adr negatif diganti median adr (> 0) pada kelompok hotel, tahun, bulan, dan market segment
    kel = ["hotel", "arrival_date_year", "arrival_date_month", "market_segment"]
    neg = hotel_bersih["adr"] < 0
    med = hotel_bersih["adr"].where(hotel_bersih["adr"] > 0).groupby([hotel_bersih[c] for c in kel]).transform("median")
    hotel_bersih.loc[neg, "adr"] = med[neg]

    # 6. menghapus outlier ekstrem adr (5400, sangat jauh dari nilai tertinggi berikutnya yaitu 510)
    hotel_bersih = hotel_bersih[hotel_bersih["adr"] != 5400].copy()

    # 7. menandai baris mencurigakan (tidak dihapus)
    hotel_bersih["tanpa_ortu"] = (hotel_bersih["adults"] < 1) & ((hotel_bersih["children"] > 0) | (hotel_bersih["babies"] > 0))
    hotel_bersih["Jumlah_adult_tidak_wajar"] = hotel_bersih["adults"] > 10

    # 8. standarisasi kategori
    hotel_bersih["country"] = hotel_bersih["country"].replace({"CN": "CHN"})
    hotel_bersih["meal"] = hotel_bersih["meal"].replace({"Undefined": "SC"})

    return hotel_bersih


def baca_data_bersih(path):
    # saat dibaca ulang dari csv, tipe data string dan datetime harus dikembalikan
    df = pd.read_csv(path, dtype={"agent": "string", "company": "string"})
    df["reservation_status_date"] = pd.to_datetime(df["reservation_status_date"])
    if "arrival_date" in df.columns:
        df["arrival_date"] = pd.to_datetime(df["arrival_date"])
    return df
