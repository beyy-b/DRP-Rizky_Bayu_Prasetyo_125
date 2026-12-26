# Jalankan: streamlit run app.py
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Dashboard Kualitas Udara", layout="wide")
WARNA = "#1F6F78"
TIDAK_SEHAT = ["Tidak Sehat", "Sangat Tidak Sehat", "Berbahaya"]


@st.cache_data
def muat_data():
    berkas = Path(__file__).parent / "data" / "indonesia_kualitas_udara_ispu_enriched.csv"
    df = pd.read_csv(berkas, parse_dates=["observation_datetime"])
    df["tanggal"] = df["observation_datetime"].dt.date
    df["bulan"] = df["observation_datetime"].dt.strftime("%Y-%m")
    return df


def hitung_kpi(d):
    return [d["ispu_calculated_index"].mean(),
            d["pm25_concentration_ugm3"].mean(),
            d["ispu_category"].isin(TIDAK_SEHAT).mean() * 100,
            d["projected_ispa_clinic_burden_score"].mean()]


def tampilkan(tabel, x, y, garis=False):
    """Grafik dari pivot table, lengkap dengan tabel angkanya."""
    label = {"rata_ispu": "Rata-rata ISPU", "region_type": "", "bulan": "Bulan",
             "monitoring_station_name": ""}
    if garis:
        fig = px.line(tabel, x=x, y=y, markers=True, labels=label)
        fig.update_xaxes(type="category")
        fig.update_yaxes(rangemode="tozero")
    else:
        fig = px.bar(tabel, x=x, y=y, orientation="h", text_auto=".1f", labels=label)
        fig.update_yaxes(categoryorder="total ascending")
    fig.update_traces(**({"line_color": WARNA} if garis else {"marker_color": WARNA}))
    st.plotly_chart(fig)
    with st.expander("Lihat pivot table"):
        st.dataframe(tabel.round(2), hide_index=True)


def pivot(d, kolom):
    return (d.pivot_table(index=kolom, values="ispu_calculated_index", aggfunc="mean")
            .reset_index().rename(columns={"ispu_calculated_index": "rata_ispu"}))


df = muat_data()

# Filter
st.sidebar.header("Filter")
rentang = st.sidebar.date_input("Rentang tanggal", (df["tanggal"].min(), df["tanggal"].max()),
                                min_value=df["tanggal"].min(), max_value=df["tanggal"].max())
daftar_kawasan = sorted(df["region_type"].unique())
kawasan = st.sidebar.multiselect("Jenis kawasan", daftar_kawasan, default=daftar_kawasan)
stasiun = st.sidebar.multiselect(
    "Stasiun (kosong = semua)",
    sorted(df.loc[df["region_type"].isin(kawasan), "monitoring_station_name"].unique()))
daftar_kategori = ["Baik", "Sedang", *TIDAK_SEHAT]
kategori = st.sidebar.multiselect("Kategori ISPU", daftar_kategori, default=daftar_kategori)

if len(rentang) != 2:
    st.info("Pilih juga tanggal akhir.")
    st.stop()

data = df[df["tanggal"].between(*rentang) & df["region_type"].isin(kawasan)
          & df["ispu_category"].isin(kategori)]
if stasiun:
    data = data[data["monitoring_station_name"].isin(stasiun)]
if data.empty:
    st.warning("Tidak ada data untuk pilihan ini. Tambahkan pilihan pada filter.")
    st.stop()

# KPI, dibandingkan dengan seluruh data
st.title("Dashboard Kualitas Udara Indonesia (ISPU)")
st.caption("Data 2 Januari sampai 22 Oktober 2026. Angka kecil di bawah KPI adalah "
           "selisih terhadap seluruh data.")
kolom = st.columns(5)
kolom[0].metric("Jumlah observasi", f"{len(data):,}".replace(",", "."))
nama = ["Rata-rata ISPU", "Rata-rata PM2.5 (µg/m³)", "Tidak Sehat ke atas (%)",
        "Skor beban ISPA (0–10)"]
for k, n, v, semua in zip(kolom[1:], nama, hitung_kpi(data), hitung_kpi(df)):
    k.metric(n, f"{v:.2f}", f"{v - semua:+.2f}" if abs(v - semua) >= 0.005 else None,
             delta_color="inverse")

t1, t2, t3, t4 = st.tabs(["Kawasan", "Tren bulanan", "Stasiun", "Data bersih"])
with t1:
    st.subheader("Kawasan mana yang paling berisiko?")
    p = pivot(data, "region_type").sort_values("rata_ispu", ascending=False)
    tampilkan(p, "rata_ispu", "region_type")
    a = p.iloc[0]
    st.info(f"Tertinggi: **{a.region_type}** (ISPU {a.rata_ispu:.1f}). "
            "Acuan: dahulukan pengawasan emisi dan layanan kesehatan di kawasan ini.")
with t2:
    st.subheader("Kapan kualitas udara memburuk?")
    p = pivot(data, "bulan")
    tampilkan(p, "bulan", "rata_ispu", garis=True)
    a = p.loc[p["rata_ispu"].idxmax()]
    st.info(f"Puncak: **{a.bulan}** (ISPU {a.rata_ispu:.1f}). "
            "Acuan: siapkan peringatan dan layanan ISPA sebelum periode puncak.")
    st.caption("Oktober 2026 hanya sampai tanggal 22.")
with t3:
    st.subheader("Stasiun mana yang perlu ditangani lebih dulu?")
    p = pivot(data, "monitoring_station_name").nlargest(10, "rata_ispu")
    tampilkan(p, "rata_ispu", "monitoring_station_name")
    a = p.iloc[0]
    st.info(f"Tertinggi: **{a.monitoring_station_name}** (ISPU {a.rata_ispu:.1f}). "
            "Acuan: jadikan lokasi ini prioritas inspeksi lapangan.")
with t4:
    tabel = data.drop(columns=["tanggal", "bulan"])
    st.dataframe(tabel, hide_index=True)
    st.download_button("Unduh data terfilter (CSV)", tabel.to_csv(index=False),
                       "data_terfilter.csv", "text/csv")
    st.caption("Kolom provinsi tidak konsisten antar baris pada stasiun yang sama, "
               "jadi tidak dipakai untuk analisis.")
