"""Tahap 3: memeriksa nilai kosong dan kesesuaian tipe data."""
from pathlib import Path
import pandas as pd

FOLDER = Path(__file__).resolve().parent
INPUT = FOLDER / "hasil_perbaikan" / "02_teks_standar.csv"
OUTPUT = FOLDER / "hasil_perbaikan" / "03_tipe_data_dicek.csv"
LAPORAN = FOLDER / "hasil_analisis" / "laporan_nilai_kosong_tipe.csv"

df = pd.read_csv(INPUT, dtype=str, keep_default_na=False)

# Kolom yang bukan angka
KOLOM_NON_ANGKA = [
    "station_record_id", "observation_datetime", "province", "region_type",
    "monitoring_station_name", "ispu_category", "wildfire_smoke_plume_flag",
    "respiratory_health_risk_tier", "cot_atmospheric_health_rationale",
]
# Tulisan yang dianggap sama dengan kosong
PENANDA_KOSONG = ["", "nan", "na", "n/a", "null", "none", "-", "?"]

laporan = []
for kolom in df.columns:
    kosong = df[kolom].str.lower().isin(PENANDA_KOSONG)

    # Cek apakah isi kolom bisa dibaca sesuai tipe yang seharusnya
    if kolom == "observation_datetime":
        tipe = "tanggal"
        gagal = pd.to_datetime(df[kolom], format="%Y-%m-%d %H:%M:%S", errors="coerce").isna()
    elif kolom == "wildfire_smoke_plume_flag":
        tipe = "boolean"
        gagal = ~df[kolom].isin(["True", "False"])
    elif kolom in KOLOM_NON_ANGKA:
        tipe = "teks"
        gagal = kosong
    else:
        tipe = "angka"
        gagal = pd.to_numeric(df[kolom], errors="coerce").isna()

    laporan.append({
        "kolom": kolom,
        "tipe_seharusnya": tipe,
        "nilai_kosong": int(kosong.sum()),
        "format_tidak_valid": int((gagal & ~kosong).sum()),
    })

laporan = pd.DataFrame(laporan)
laporan.to_csv(LAPORAN, index=False)

# Tahap ini hanya memeriksa, isi data tidak diubah
df.to_csv(OUTPUT, index=False)

print(f"Total nilai kosong       : {laporan['nilai_kosong'].sum()}")
print(f"Total format tidak valid : {laporan['format_tidak_valid'].sum()}")
print(f"Disimpan ke              : {OUTPUT.name} dan {LAPORAN.name}")
