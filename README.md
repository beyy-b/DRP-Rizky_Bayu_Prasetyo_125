# Dashboard Kualitas Udara Indonesia (ISPU)

Nama: Rizky Bayu Prasetyo
NIM: 1305625025

## Tujuan
Memantau kawasan, periode, dan stasiun dengan kualitas udara paling berisiko.

## Sumber data
(https://www.kaggle.com/datasets/luthfimuthathohirin/indonesia-kualitas-udara-polusi-ispu-2026)

## Perubahan dataset
- Repositori lama: https://github.com/beyy-b/DRP-Rizky_Bayu_Prasetyo-125.git
- Dataset lama: NASA JPL Asteroid (https://www.kaggle.com/datasets/sakhawat18/asteroid-dataset)
- Dataset baru: Kualitas Udara Indonesia (ISPU) (https://www.kaggle.com/datasets/luthfimuthathohirin/indonesia-kualitas-udara-polusi-ispu-2026)
- Alasan: Dataset lama kurang memberi ide untuk topik yang ingin dibahas, sehingga saya memutuskan untuk mengganti dataset tersebut tanpa menghapusnya.

## Isi dashboard
KPI, filter (tanggal, jenis kawasan, stasiun, kategori ISPU), tiga grafik berbasis pivot table, dan tabel data bersih.

## Catatan data
Kolom provinsi tidak konsisten (satu stasiun tercatat di beberapa provinsi), sehingga tidak dipakai untuk analisis.

## Cara menjalankan
    pip install -r requirements.txt
    streamlit run app.py
