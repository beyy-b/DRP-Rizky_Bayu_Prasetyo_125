"""Tahap 4: memeriksa apakah antar kolom saling konsisten."""
from pathlib import Path
import pandas as pd

FOLDER = Path(__file__).resolve().parent
INPUT = FOLDER / "hasil_perbaikan" / "03_tipe_data_dicek.csv"
OUTPUT = FOLDER / "hasil_perbaikan" / "04_data_bersih_final.csv"
LAPORAN = FOLDER / "hasil_analisis" / "laporan_konsistensi.csv"
LAPORAN_STASIUN = FOLDER / "hasil_analisis" / "laporan_stasiun_lintas_provinsi.csv"

df = pd.read_csv(INPUT, dtype=str, keep_default_na=False)

# Versi angka hanya untuk perhitungan, data yang disimpan tetap nilai asli
pm25 = df["pm25_concentration_ugm3"].astype(float)
pm10 = df["pm10_concentration_ugm3"].astype(float)
ispu = df["ispu_calculated_index"].astype(int)
lembap = df["relative_humidity_pct"].astype(float)

# Kategori ISPU: 1-50, 51-100, 101-200, 201-300, di atas 300
kategori_seharusnya = pd.cut(
    ispu,
    bins=[0, 50, 100, 200, 300, float("inf")],
    labels=["Baik", "Sedang", "Tidak Sehat", "Sangat Tidak Sehat", "Berbahaya"],
    include_lowest=True,
).astype(str)

# Jumlah baris yang melanggar tiap aturan
aturan = {
    "Kategori ISPU tidak sesuai angka indeks": (df["ispu_category"] != kategori_seharusnya),
    "PM2.5 lebih besar dari PM10": (pm25 > pm10),
    "Rasio PM2.5/PM10 tidak cocok": (
        (pm25 / pm10 - df["particulate_ratio_pm25_to_pm10"].astype(float)).abs() > 0.005
    ),
    "Kelembapan di luar 0-100 persen": ~lembap.between(0, 100),
}

# Nama stasiun seharusnya hanya berada di satu provinsi
per_stasiun = df.groupby("monitoring_station_name", as_index=False).agg(
    jumlah_provinsi=("province", "nunique"),
    daftar_provinsi=("province", lambda s: "; ".join(sorted(s.unique()))),
    jumlah_baris=("province", "size"),
)
lintas = per_stasiun[per_stasiun["jumlah_provinsi"] > 1]
lintas.to_csv(LAPORAN_STASIUN, index=False)

laporan = pd.DataFrame(
    [{"pemeriksaan": nama, "jumlah_pelanggaran": int(m.sum())} for nama, m in aturan.items()]
    + [{"pemeriksaan": "Stasiun tercatat di lebih dari satu provinsi",
        "jumlah_pelanggaran": len(lintas)}]
)
laporan.to_csv(LAPORAN, index=False)

# Data tidak diubah: tidak ada sumber acuan untuk menentukan provinsi yang benar
df.to_csv(OUTPUT, index=False)

print(laporan.to_string(index=False))
print(f"Total stasiun : {len(per_stasiun)}")
print(f"Disimpan ke   : {OUTPUT.name}")
