"""Tahap 1: menghapus baris duplikat."""
from pathlib import Path
import pandas as pd

# Lokasi file dihitung dari folder skrip ini, jadi bisa dijalankan dari mana saja
FOLDER = Path(__file__).resolve().parent
INPUT = FOLDER / "data_mentah" / "indonesia_kualitas_udara_ispu_enriched.csv"
OUTPUT = FOLDER / "hasil_perbaikan" / "01_tanpa_duplikat.csv"

# Semua kolom dibaca sebagai teks supaya nilai asli tidak berubah format
df = pd.read_csv(INPUT, dtype=str, keep_default_na=False)

# Salinan khusus untuk pembanding: spasi dirapikan dan huruf dikecilkan,
# sehingga "Riau" dan " riau " tetap dikenali sebagai duplikat
pembanding = df.apply(
    lambda kolom: kolom.str.strip().str.replace(r"\s+", " ", regex=True).str.lower()
)
duplikat = pembanding.duplicated(keep="first")

# Pemeriksaan tambahan pada sisa data (hanya dilaporkan, tidak dihapus)
sisa = pembanding[~duplikat]
id_ganda = sisa["station_record_id"].duplicated().sum()
# ID dan narasi (yang memuat ID) dikeluarkan dari perbandingan
isi_ganda = sisa.drop(
    columns=["station_record_id", "cot_atmospheric_health_rationale"]
).duplicated().sum()

# Buang baris duplikat, kemunculan pertama dipertahankan
hasil = df[~duplikat]
hasil.to_csv(OUTPUT, index=False)

print(f"Baris awal               : {len(df)}")
print(f"Duplikat penuh dihapus   : {duplikat.sum()}")
print(f"ID rekaman ganda         : {id_ganda}")
print(f"Isi sama selain ID/narasi: {isi_ganda}")
print(f"Baris akhir              : {len(hasil)}")
print(f"Disimpan ke              : {OUTPUT.name}")
