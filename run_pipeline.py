# run_pipeline.py
# menjalankan seluruh pipeline dari data mentah sampai data siap analisis
# cara pakai (dari folder utama repo):  python run_pipeline.py

import os
import sys

import pandas as pd

sys.path.append("src")
from cleaning import baca_data_mentah, cek_h1_h2_sama_dengan_hotel, bersihkan_data
from transformation import tambah_fitur, buat_subset, ringkas_dimensi, buat_tabel_bulanan
from validation import hitung_indikator, validation, cek_integrasi, perbandingan

RAW = "data/raw/"
INTERIM = "data/interim/"
PROCESSED = "data/processed/"

for folder in [INTERIM, PROCESSED]:
    os.makedirs(folder, exist_ok=True)

print("1. Membaca data mentah")
hotel, h1, h2 = baca_data_mentah(RAW)
print("   hotels.csv:", hotel.shape, "| H1.csv:", h1.shape, "| H2.csv:", h2.shape)
print("   H1 + H2 sama dengan hotels.csv?", cek_h1_h2_sama_dengan_hotel(hotel, h1, h2))

print("\n2. Cleaning")
hotel_bersih = bersihkan_data(hotel)
hotel_bersih.to_csv(INTERIM + "hotel_bersih.csv", index=False)
print("   shape data bersih:", hotel_bersih.shape)

print("\n3. Transformasi dan integrasi")
df = tambah_fitur(hotel_bersih)
df_realized, df_analisis = buat_subset(df)
tabel_booking, tabel_tarif, tabel_bulanan = buat_tabel_bulanan(df, df_realized)
df.to_csv(PROCESSED + "hotel_processed.csv", index=False)
tabel_bulanan.to_csv(PROCESSED + "tabel_bulanan.csv", index=False)
cek_integrasi(tabel_bulanan, tabel_booking, df)

print("\n4. Validasi")
hasil_validasi = validation(hotel, df, h1, h2)

print("\n5. Perbandingan kualitas data sebelum dan sesudah")
sebelum = hitung_indikator(hotel)
sesudah = hitung_indikator(hotel_bersih)
banding = sebelum.merge(sesudah, on="indikator", suffixes=("_sebelum", "_sesudah"))
banding["selisih"] = (banding["nilai_persen_sesudah"] - banding["nilai_persen_sebelum"]).round(3)
print(banding.to_string(index=False))
print()
print(perbandingan(hotel, hotel_bersih).to_string(index=False))

print("\nSelesai. File data hasil preprocessing tersimpan di data/interim dan data/processed.")
