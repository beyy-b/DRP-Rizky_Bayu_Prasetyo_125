"""Tahap 2: merapikan spasi dan menyeragamkan format huruf."""
from pathlib import Path
import re
import pandas as pd

FOLDER = Path(__file__).resolve().parent
INPUT = FOLDER / "hasil_perbaikan" / "01_tanpa_duplikat.csv"
OUTPUT = FOLDER / "hasil_perbaikan" / "02_teks_standar.csv"

df = pd.read_csv(INPUT, dtype=str, keep_default_na=False)
sebelum = df.copy()  # disimpan untuk menghitung jumlah perubahan

# 1) Hapus spasi berlebih di awal dan akhir pada semua kolom
for kolom in df.columns:
    df[kolom] = df[kolom].str.strip()

# 2) Format huruf hanya diterapkan pada kolom KATEGORI.
#    ID, tanggal, angka, dan kalimat narasi sengaja tidak diubah.
KOLOM_KATEGORI = [
    "province",
    "region_type",
    "monitoring_station_name",
    "ispu_category",
    "respiratory_health_risk_tier",
]

# str.title() akan merusak singkatan (DKI -> Dki, SPKU -> Spku),
# jadi singkatan dikembalikan ke huruf kapital setelahnya
SINGKATAN = ["SPKU", "DKI", "DI", "PLTU", "BSD", "HI", "GAW", "GBK", "KIIC"]
POLA_SINGKATAN = re.compile(r"\b(" + "|".join(SINGKATAN) + r")\b", flags=re.IGNORECASE)

for kolom in KOLOM_KATEGORI:
    df[kolom] = (
        df[kolom]
        .str.replace(r"\s+", " ", regex=True)  # spasi ganda di tengah teks
        .str.title()
        .str.replace(POLA_SINGKATAN, lambda m: m.group(1).upper(), regex=True)
    )

df.to_csv(OUTPUT, index=False)

print(f"Jumlah sel yang berubah : {(df != sebelum).sum().sum()}")
for kolom in KOLOM_KATEGORI:
    print(f"- {kolom}: {sebelum[kolom].nunique()} -> {df[kolom].nunique()} kategori unik")
print(f"Duplikat setelah standarisasi : {df.duplicated().sum()}")
print(f"Disimpan ke : {OUTPUT.name}")
