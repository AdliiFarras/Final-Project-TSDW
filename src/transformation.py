# transformation.py
# kumpulan fungsi untuk Task C3 (transformasi), C4 (integrasi), dan C5 (sensitivity analysis)
# logika di file ini sama dengan yang ada di notebook 03 dan 04

import numpy as np
import pandas as pd

BULAN = {"January": 1, "February": 2, "March": 3, "April": 4, "May": 5, "June": 6,
         "July": 7, "August": 8, "September": 9, "October": 10, "November": 11, "December": 12}
NAMA_BULAN = list(BULAN.keys())


def tambah_fitur(hotel_bersih):
    df = hotel_bersih.copy()

    # feature construction: lama menginap dan pendapatan (hanya booking yang tidak batal)
    df["total_nights"] = df["stays_in_week_nights"] + df["stays_in_weekend_nights"]
    df["pendapatan"] = (df["adr"] * df["total_nights"]).where(df["is_canceled"] == 0, 0)

    # date/time transformation: bulan teks -> angka, lalu digabung jadi satu tanggal
    df["arrival_month_num"] = df["arrival_date_month"].map(BULAN)
    df["arrival_date"] = pd.to_datetime(dict(
        year=df["arrival_date_year"],
        month=df["arrival_month_num"],
        day=df["arrival_date_day_of_month"]))
    return df


def buat_subset(df):
    # filtering dan subsetting, data asli tidak dihapus
    df_realized = df[df["is_canceled"] == 0].copy()
    df_analisis = df[~(df["tanpa_ortu"] | df["Jumlah_adult_tidak_wajar"])].copy()
    return df_realized, df_analisis


def ringkas_dimensi(d, kolom):
    # grouping dan aggregation per market segment / distribution channel
    t = d.groupby(kolom).agg(
        jumlah_booking=("is_canceled", "size"),
        booking_batal=("is_canceled", "sum"),
        pendapatan_terealisasi=("pendapatan", "sum"),
    )
    t["persen_booking"] = t["jumlah_booking"] / t["jumlah_booking"].sum() * 100
    t["cancel_rate"] = t["booking_batal"] / t["jumlah_booking"] * 100
    t["persen_pendapatan"] = t["pendapatan_terealisasi"] / t["pendapatan_terealisasi"].sum() * 100
    t["pendapatan_terealisasi"] = t["pendapatan_terealisasi"] / 1e6          # dalam juta
    t["catatan"] = np.where(t.index == "Undefined",
                            "kategori Undefined: dicatat, tidak diinterpretasikan", "")
    return t.sort_values("jumlah_booking", ascending=False).round(2)


def buat_tabel_bulanan(df, df_realized):
    # data integration: tabel booking + tabel tarif digabung dengan kunci hotel, tahun, bulan
    kunci = ["hotel", "arrival_date_year", "arrival_month_num"]

    tabel_booking = df.groupby(kunci).agg(
        n_booking=("is_canceled", "size"),
        n_batal=("is_canceled", "sum"),
    ).reset_index()

    tabel_tarif = df_realized.groupby(kunci).agg(
        n_menginap=("is_canceled", "size"),
        adr_mean=("adr", "mean"),
        pendapatan_total=("pendapatan", "sum"),
    ).reset_index()

    tabel_bulanan = tabel_booking.merge(tabel_tarif, on=kunci, how="left", validate="one_to_one")
    tabel_bulanan["n_menginap"] = tabel_bulanan["n_menginap"].fillna(0)
    tabel_bulanan["pendapatan_total"] = tabel_bulanan["pendapatan_total"].fillna(0)
    tabel_bulanan["cancel_rate"] = (tabel_bulanan["n_batal"] / tabel_bulanan["n_booking"] * 100).round(2)
    tabel_bulanan["adr_mean"] = tabel_bulanan["adr_mean"].round(2)
    return tabel_booking, tabel_tarif, tabel_bulanan


def bulan_paling_ramai(d, nama_hotel):
    # rata-rata booking per tahun pada tiap bulan, karena Juli dan Agustus punya 3 tahun data
    dh = d[d["hotel"] == nama_hotel]
    bln = dh["arrival_date_month"].map(BULAN)
    jumlah = dh.groupby(bln).size()
    n_tahun = dh.groupby(bln)["arrival_date_year"].nunique()
    rata = jumlah / n_tahun
    return NAMA_BULAN[int(rata.idxmax()) - 1]


def metrik_kunci(nama, d):
    # metrik yang dipakai untuk membandingkan beberapa versi data
    seg = d["market_segment"].value_counts(normalize=True) * 100
    kanal = d["distribution_channel"].value_counts(normalize=True) * 100
    return {
        "versi": nama,
        "n_baris": len(d),
        "cancel_rate_%": round(d["is_canceled"].mean() * 100, 2),
        "adr_city": round(d[d["hotel"] == "City Hotel"]["adr"].mean(), 2),
        "adr_resort": round(d[d["hotel"] == "Resort Hotel"]["adr"].mean(), 2),
        "segmen_terbanyak": seg.index[0],
        "persen_segmen_terbanyak": round(seg.iloc[0], 2),
        "kanal_terbanyak": kanal.index[0],
        "persen_kanal_terbanyak": round(kanal.iloc[0], 2),
        "bulan_ramai_city": bulan_paling_ramai(d, "City Hotel"),
        "bulan_ramai_resort": bulan_paling_ramai(d, "Resort Hotel"),
    }
