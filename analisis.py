"""
analisis.py
Tahap Analisis Data Kualitas Udara Indonesia (ISPU)
Tujuan Dashboard:
Memantau kondisi kualitas udara nasional (ISPU & PM2.5), mengidentifikasi wilayah
dan jenis kawasan paling berisiko, melacak tren bulanan & pertumbuhan periode,
serta memetakan proporsi kategori udara dan proyeksi beban kesehatan (ISPA).
"""

from pathlib import Path
import pandas as pd

# ==============================================================================
# 1. PERSIAPAN DATA
# ==============================================================================
BASE_DIR = Path(__file__).resolve().parent
CANDIDATE_PATHS = [
    BASE_DIR / "indonesia_kualitas_udara_ispu_enriched.csv",
    BASE_DIR / "data" / "indonesia_kualitas_udara_ispu_enriched.csv",
    Path("user_uploaded_files/ttl=63d/user_uploaded/indonesia_kualitas_udara_ispu_enriched.csv"),
]
DATA_PATH = next((p for p in CANDIDATE_PATHS if p.exists()), CANDIDATE_PATHS[0])

OUTPUT_DIR = BASE_DIR / "hasil_analisis"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(
    DATA_PATH,
    sep=",",
    parse_dates=["observation_datetime"],
)

print("=== 1. PERSIAPAN DATA ===")
print("Ukuran data (baris, kolom):", df.shape)
print("\nTipe data kolom utama:")
print(df[["observation_datetime", "ispu_calculated_index", "pm25_concentration_ugm3", "province"]].dtypes)

# ==============================================================================
# 2. PEMETAAN KOLOM (WAKTU, ANGKA, KATEGORI, IDENTITAS)
# ==============================================================================
pemetaan_kolom = [
    # Waktu
    {"kolom": "observation_datetime", "peran": "Waktu", "keterangan": "Tanggal dan jam observasi untuk analisis tren dan pertumbuhan"},
    # Identitas
    {"kolom": "station_record_id", "peran": "Identitas", "keterangan": "ID unik setiap rekaman observasi stasiun"},
    {"kolom": "monitoring_station_name", "peran": "Identitas", "keterangan": "Nama stasiun pemantauan kualitas udara (SPKU)"},
    # Kategori
    {"kolom": "province", "peran": "Kategori", "keterangan": "Provinsi lokasi stasiun pemantauan"},
    {"kolom": "region_type", "peran": "Kategori", "keterangan": "Klasifikasi jenis kawasan (Jabodetabek, Karhutla, Industri, dll.)"},
    {"kolom": "ispu_category", "peran": "Kategori", "keterangan": "Kategori mutu udara ISPU (Baik, Sedang, Tidak Sehat, Sangat Tidak Sehat, Berbahaya)"},
    {"kolom": "respiratory_health_risk_tier", "peran": "Kategori", "keterangan": "Tingkat risiko kesehatan pernapasan (Tier 1 - Tier 4)"},
    {"kolom": "wildfire_smoke_plume_flag", "peran": "Kategori", "keterangan": "Penanda indikasi kabut asap karhutla (True/False)"},
    {"kolom": "cot_atmospheric_health_rationale", "peran": "Kategori", "keterangan": "Catatan deskriptif rasional atmosfer dan kesehatan"},
    # Angka
    {"kolom": "ispu_calculated_index", "peran": "Angka", "keterangan": "Nilai indeks ISPU hasil perhitungan"},
    {"kolom": "pm25_concentration_ugm3", "peran": "Angka", "keterangan": "Konsentrasi partikulat halus PM2.5 (ug/m3)"},
    {"kolom": "pm10_concentration_ugm3", "peran": "Angka", "keterangan": "Konsentrasi partikulat PM10 (ug/m3)"},
    {"kolom": "sulfur_dioxide_so2_ugm3", "peran": "Angka", "keterangan": "Konsentrasi gas SO2 (ug/m3)"},
    {"kolom": "nitrogen_dioxide_no2_ugm3", "peran": "Angka", "keterangan": "Konsentrasi gas NO2 (ug/m3)"},
    {"kolom": "carbon_monoxide_co_ugm3", "peran": "Angka", "keterangan": "Konsentrasi gas CO (ug/m3)"},
    {"kolom": "ozone_o3_ugm3", "peran": "Angka", "keterangan": "Konsentrasi gas O3 (ug/m3)"},
    {"kolom": "ambient_temperature_celsius", "peran": "Angka", "keterangan": "Suhu udara ambien (Celsius)"},
    {"kolom": "relative_humidity_pct", "peran": "Angka", "keterangan": "Kelembapan udara relatif (%)"},
    {"kolom": "wind_speed_kmh", "peran": "Angka", "keterangan": "Kecepatan angin (km/jam)"},
    {"kolom": "rainfall_intensity_mm", "peran": "Angka", "keterangan": "Intensitas curah hujan (mm/jam)"},
    {"kolom": "who_aqg_exceedance_factor", "peran": "Angka", "keterangan": "Faktor pelampauan baku mutu harian WHO"},
    {"kolom": "particulate_ratio_pm25_to_pm10", "peran": "Angka", "keterangan": "Rasio PM2.5 terhadap PM10"},
    {"kolom": "combustion_signature_index", "peran": "Angka", "keterangan": "Indeks jejak pembakaran"},
    {"kolom": "atmospheric_stagnation_index", "peran": "Angka", "keterangan": "Indeks stagnasi atmosferik"},
    {"kolom": "projected_ispa_clinic_burden_score", "peran": "Angka", "keterangan": "Skor proyeksi beban kunjungan faskes ISPA (skala 0-10)"},
    {"kolom": "confidence_score", "peran": "Angka", "keterangan": "Skor tingkat kepercayaan data observasi"},
]

df_pemetaan = pd.DataFrame(pemetaan_kolom)
df_pemetaan.to_csv(OUTPUT_DIR / "01_pemetaan_kolom.csv", index=False)

# ==============================================================================
# 3. KOLOM TURUNAN DARI KOLOM WAKTU
# ==============================================================================
tgl = df["observation_datetime"]
df["tahun"] = tgl.dt.year
df["bulan"] = tgl.dt.to_period("M").dt.to_timestamp()  # tanggal hari ke-1 tiap bulan agar berurutan
df["kuartal"] = "Q" + tgl.dt.quarter.astype(str) + " " + tgl.dt.year.astype(str)
df["nama_hari"] = tgl.dt.day_name()

# ==============================================================================
# 4. PERHITUNGAN KPI UTAMA (5 KPI RELEVAN)
# ==============================================================================
total_observasi = df["station_record_id"].nunique()
jumlah_stasiun = df["monitoring_station_name"].nunique()
jumlah_provinsi = df["province"].nunique()
rata_rata_ispu = df["ispu_calculated_index"].mean()
rata_rata_pm25 = df["pm25_concentration_ugm3"].mean()
jumlah_tidak_sehat = df["ispu_category"].isin(["Tidak Sehat", "Sangat Tidak Sehat", "Berbahaya"]).sum()
rasio_tidak_sehat = jumlah_tidak_sehat / total_observasi
rata_rata_beban_ispa = df["projected_ispa_clinic_burden_score"].mean()

kpi_list = [
    {"kpi": "Total Observasi Unik", "nilai": total_observasi, "satuan": "rekaman", "rumus": "nunique(station_record_id)"},
    {"kpi": "Jumlah Stasiun & Provinsi", "nilai": f"{jumlah_stasiun} stasiun / {jumlah_provinsi} provinsi", "satuan": "lokasi", "rumus": "nunique(monitoring_station_name, province)"},
    {"kpi": "Rata-rata Indeks ISPU", "nilai": round(rata_rata_ispu, 2), "satuan": "indeks", "rumus": "mean(ispu_calculated_index)"},
    {"kpi": "Rata-rata Konsentrasi PM2.5", "nilai": round(rata_rata_pm25, 2), "satuan": "ug/m3", "rumus": "mean(pm25_concentration_ugm3)"},
    {"kpi": "Rasio Udara Tidak Sehat ke Atas", "nilai": round(rasio_tidak_sehat * 100, 2), "satuan": "%", "rumus": "jumlah(Tidak Sehat/Sangat Tidak Sehat/Berbahaya) / total_observasi"},
    {"kpi": "Rata-rata Proyeksi Beban Faskes ISPA", "nilai": round(rata_rata_beban_ispa, 2), "satuan": "skor (0-10)", "rumus": "mean(projected_ispa_clinic_burden_score)"},
]

df_kpi = pd.DataFrame(kpi_list)
df_kpi.to_csv(OUTPUT_DIR / "02_kpi_utama.csv", index=False)

print("\n=== 4. KPI UTAMA ===")
print(f"Total Observasi    : {total_observasi:,}")
print(f"Stasiun / Provinsi : {jumlah_stasiun} / {jumlah_provinsi}")
print(f"Rata-rata ISPU     : {rata_rata_ispu:,.2f}")
print(f"Rata-rata PM2.5    : {rata_rata_pm25:,.2f} ug/m3")
print(f"Rasio Tidak Sehat+ : {rasio_tidak_sehat:.1%}")
print(f"Rata2 Beban ISPA   : {rata_rata_beban_ispa:,.2f}")

# ==============================================================================
# 5. PENGELOMPOKAN (GROUPING) BERDASARKAN KATEGORI
# ==============================================================================
# 5a. Grouping per Provinsi (total, rata-rata, banyak observasi) - diurutkan dari terbesar
per_provinsi = (
    df.groupby("province", as_index=False)
    .agg(
        jumlah_observasi=("station_record_id", "count"),
        total_ispu=("ispu_calculated_index", "sum"),
        rata_rata_ispu=("ispu_calculated_index", "mean"),
        rata_rata_pm25=("pm25_concentration_ugm3", "mean"),
        rata_rata_beban_ispa=("projected_ispa_clinic_burden_score", "mean"),
    )
    .sort_values("total_ispu", ascending=False)
    .round(2)
)
per_provinsi.to_csv(OUTPUT_DIR / "03_grouping_provinsi.csv", index=False)

# 5b. Grouping per Jenis Kawasan (region_type) - diurutkan dari terbesar
per_kawasan = (
    df.groupby("region_type", as_index=False)
    .agg(
        jumlah_observasi=("station_record_id", "count"),
        total_ispu=("ispu_calculated_index", "sum"),
        rata_rata_ispu=("ispu_calculated_index", "mean"),
        rata_rata_pm25=("pm25_concentration_ugm3", "mean"),
        kasus_karhutla=("wildfire_smoke_plume_flag", "sum"),
        rata_rata_beban_ispa=("projected_ispa_clinic_burden_score", "mean"),
    )
    .sort_values("total_ispu", ascending=False)
    .round(2)
)
per_kawasan.to_csv(OUTPUT_DIR / "04_grouping_kawasan.csv", index=False)

# 5c. Pivot Table (Tabel Silang Dua Kategori: Jenis Kawasan x Kuartal)
pivot_kawasan_kuartal = df.pivot_table(
    index="region_type",
    columns="kuartal",
    values="ispu_calculated_index",
    aggfunc="mean",
).round(2)
pivot_kawasan_kuartal.to_csv(OUTPUT_DIR / "05_pivot_kawasan_kuartal.csv")

# ==============================================================================
# 6. ANALISIS TREN & PERINGKAT
# ==============================================================================
# 6a. Tabel Tren per Bulan (plus pertumbuhan bulanan)
per_bulan = (
    df.groupby("bulan", as_index=False)
    .agg(
        jumlah_observasi=("station_record_id", "count"),
        total_ispu=("ispu_calculated_index", "sum"),
        rata_rata_ispu=("ispu_calculated_index", "mean"),
        rata_rata_pm25=("pm25_concentration_ugm3", "mean"),
    )
    .sort_values("bulan")
)
per_bulan["pertumbuhan_total_ispu_pct"] = (per_bulan["total_ispu"].pct_change() * 100).round(2)
per_bulan["pertumbuhan_rata2_ispu_pct"] = (per_bulan["rata_rata_ispu"].pct_change() * 100).round(2)
per_bulan = per_bulan.round(2)
per_bulan.to_csv(OUTPUT_DIR / "06_tren_bulanan.csv", index=False)

# 6b. Tabel Pertumbuhan per Tahun (pct_change)
per_tahun = (
    df.groupby("tahun", as_index=False)
    .agg(
        jumlah_observasi=("station_record_id", "count"),
        total_ispu=("ispu_calculated_index", "sum"),
        rata_rata_ispu=("ispu_calculated_index", "mean"),
        rata_rata_pm25=("pm25_concentration_ugm3", "mean"),
    )
    .sort_values("tahun")
)
per_tahun["pertumbuhan_tahunan_pct"] = (per_tahun["total_ispu"].pct_change() * 100).round(2)
per_tahun = per_tahun.round(2)
per_tahun.to_csv(OUTPUT_DIR / "07_pertumbuhan_tahunan.csv", index=False)

# 6c. Periode Paling Tinggi (berdasarkan rata-rata ISPU dan total ISPU)
bulan_ispu_tertinggi = per_bulan.nlargest(1, "rata_rata_ispu").assign(kriteria="Rata-rata ISPU Tertinggi")
bulan_total_tertinggi = per_bulan.nlargest(1, "total_ispu").assign(kriteria="Total ISPU Tertinggi")
periode_tertinggi = pd.concat([bulan_ispu_tertinggi, bulan_total_tertinggi], ignore_index=True)
periode_tertinggi.to_csv(OUTPUT_DIR / "08_periode_tertinggi.csv", index=False)

# 6d. Data dengan Nilai Tertinggi (Top 5 Stasiun & Top 5 Observasi ISPU Tertinggi)
top5_stasiun = (
    df.groupby("monitoring_station_name")["ispu_calculated_index"]
    .mean()
    .nlargest(5)
    .round(2)
    .reset_index(name="rata_rata_ispu")
)
top5_stasiun.to_csv(OUTPUT_DIR / "09_top5_stasiun_ispu.csv", index=False)

top5_observasi = (
    df.nlargest(5, "ispu_calculated_index")[
        [
            "station_record_id",
            "observation_datetime",
            "province",
            "monitoring_station_name",
            "ispu_calculated_index",
            "ispu_category",
            "pm25_concentration_ugm3",
            "respiratory_health_risk_tier",
        ]
    ]
)
top5_observasi.to_csv(OUTPUT_DIR / "10_top5_observasi_tertinggi.csv", index=False)

# 6e. Porsi Terbesar tiap Kategori (value_counts(normalize=True))
porsi_kategori_ispu = (
    df["ispu_category"]
    .value_counts(normalize=True)
    .mul(100)
    .round(2)
    .reset_index()
)
porsi_kategori_ispu.columns = ["ispu_category", "porsi_persen"]
porsi_kategori_ispu["jumlah_observasi"] = porsi_kategori_ispu["ispu_category"].map(df["ispu_category"].value_counts())
porsi_kategori_ispu.to_csv(OUTPUT_DIR / "11_porsi_kategori_ispu.csv", index=False)

porsi_risiko = (
    df["respiratory_health_risk_tier"]
    .value_counts(normalize=True)
    .mul(100)
    .round(2)
    .reset_index()
)
porsi_risiko.columns = ["respiratory_health_risk_tier", "porsi_persen"]
porsi_risiko["jumlah_observasi"] = porsi_risiko["respiratory_health_risk_tier"].map(df["respiratory_health_risk_tier"].value_counts())
porsi_risiko.to_csv(OUTPUT_DIR / "12_porsi_risiko_kesehatan.csv", index=False)

print(f"\nSemua 12 tabel hasil analisis berhasil disimpan ke folder: {OUTPUT_DIR}")