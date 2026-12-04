"""Tahap 5: ringkasan analisis dari data bersih."""
from pathlib import Path
import pandas as pd

FOLDER = Path(__file__).resolve().parent
INPUT = FOLDER / "hasil_perbaikan" / "04_data_bersih_final.csv"
HASIL = FOLDER / "hasil_analisis"

df = pd.read_csv(INPUT, parse_dates=["observation_datetime"])

# 1) Rata-rata kualitas udara per provinsi, diurutkan dari ISPU tertinggi
per_provinsi = (
    df.groupby("province", as_index=False)
    .agg(
        jumlah_data=("ispu_calculated_index", "size"),
        rata_ispu=("ispu_calculated_index", "mean"),
        rata_pm25=("pm25_concentration_ugm3", "mean"),
        rata_pm10=("pm10_concentration_ugm3", "mean"),
    )
    .sort_values("rata_ispu", ascending=False)
    .round(2)
)
per_provinsi.to_csv(HASIL / "ringkasan_per_provinsi.csv", index=False)

# 2) Sebaran kategori ISPU
kategori = df["ispu_category"].value_counts().rename_axis("kategori").reset_index(name="jumlah")
kategori["persentase"] = (kategori["jumlah"] / len(df) * 100).round(2)
kategori.to_csv(HASIL / "sebaran_kategori_ispu.csv", index=False)

# 3) Tren bulanan
df["bulan"] = df["observation_datetime"].dt.strftime("%Y-%m")
per_bulan = (
    df.groupby("bulan", as_index=False)
    .agg(
        jumlah_data=("ispu_calculated_index", "size"),
        rata_ispu=("ispu_calculated_index", "mean"),
        rata_pm25=("pm25_concentration_ugm3", "mean"),
    )
    .round(2)
)
per_bulan.to_csv(HASIL / "tren_bulanan.csv", index=False)

print(per_provinsi.head(5).to_string(index=False))
print()
print(kategori.to_string(index=False))
print()
print(per_bulan.to_string(index=False))
