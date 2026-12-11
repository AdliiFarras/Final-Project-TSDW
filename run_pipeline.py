# run_pipeline.py
# menjalankan seluruh pipeline dari data mentah sampai data siap analisis
# cara pakai (dari folder utama repo):  python run_pipeline.py

import os
import sys

sys.path.append("src")
from cleaning import baca_data_mentah, cek_h1_h2_sama_dengan_hotel, bersihkan_data
from transformation import tambah_fitur, buat_subset, buat_tabel_bulanan
from validation import hitung_indikator, validation, cek_integrasi, perbandingan

os.makedirs("data/interim", exist_ok=True)
os.makedirs("data/processed", exist_ok=True)

print("1. Membaca data mentah")
hotel, h1, h2 = baca_data_mentah("data/raw/")
print("   hotels.csv:", hotel.shape, "| H1.csv:", h1.shape, "| H2.csv:", h2.shape)
print("   H1 + H2 sama dengan hotels.csv?", cek_h1_h2_sama_dengan_hotel(hotel, h1, h2))

print("\n2. Cleaning")
hotel_bersih = bersihkan_data(hotel)
hotel_bersih.to_csv("data/interim/hotel_bersih.csv", index=False)
print("   shape data bersih:", hotel_bersih.shape)

print("\n3. Transformasi dan integrasi")
df = tambah_fitur(hotel_bersih)
df_realized, df_analisis = buat_subset(df)
tabel_booking, tabel_tarif, tabel_bulanan = buat_tabel_bulanan(df, df_realized)
df.to_csv("data/processed/hotel_processed.csv", index=False)
tabel_bulanan.to_csv("data/processed/tabel_bulanan.csv", index=False)
cek_integrasi(tabel_bulanan, tabel_booking, df)

print("\n4. Validasi")
validation(hotel, df, h1, h2)

print("\n5. Perbandingan kualitas data sebelum dan sesudah")
sebelum = hitung_indikator(hotel)
sesudah = hitung_indikator(hotel_bersih)
banding = sebelum.merge(sesudah, on="indikator", suffixes=("_sebelum", "_sesudah"))
banding["selisih"] = (banding["nilai_persen_sesudah"] - banding["nilai_persen_sebelum"]).round(3)
print(banding.to_string(index=False))
print()
print(perbandingan(hotel, hotel_bersih).to_string(index=False))

print("\nSelesai. File data hasil preprocessing tersimpan di data/interim dan data/processed.")
