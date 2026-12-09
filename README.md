# Proyek Analisis Data: Bike Sharing Dataset 🚲

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://e948vt7i7qjnqfs9bvpmjs.streamlit.app/)

> **Dashboard sudah dideploy di Streamlit Community Cloud** dan bisa langsung diakses tanpa instalasi:
> 👉 **https://e948vt7i7qjnqfs9bvpmjs.streamlit.app/**

Analisis ini mengeksplorasi pola penyewaan sepeda Capital Bikeshare (Washington D.C.) selama 2011–2012 untuk melihat bagaimana musim, cuaca, dan jam memengaruhi permintaan, lalu menerjemahkannya menjadi rekomendasi operasional.

---

## 📌 Latar Belakang Masalah

Sistem bike sharing menghadapi permintaan yang naik-turun tajam. Pada saat ramai, stasiun bisa kehabisan sepeda; pada saat sepi, sepeda menganggur dan biaya operasional tetap berjalan. Agar distribusi sepeda, jadwal perawatan, dan jumlah staf lapangan bisa diatur dengan tepat, operator perlu memahami **kapan** dan **dalam kondisi apa** permintaan naik atau turun.

## ❓ Pertanyaan Bisnis

Pertanyaan disusun dengan kerangka **SMART** (Specific, Measurable, Action-oriented, Relevant, Time-bound):

1. Bagaimana pengaruh **musim** dan **kondisi cuaca** (cerah, berkabut, hujan ringan, bersalju) terhadap rata-rata jumlah penyewaan sepeda harian sepanjang 2011–2012, dan pada musim serta cuaca apa permintaan paling rendah?
2. Pada **jam berapa puncak penyewaan** terjadi di hari kerja dibandingkan akhir pekan/hari libur sepanjang 2011–2012, dan berapa selisih rata-rata penyewaan per jam antara kedua tipe hari tersebut?

## 🗂️ Dataset

[Bike Sharing Dataset](https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset) (Hadi Fanaee-T, UCI Machine Learning Repository), berisi data penyewaan Capital Bikeshare 2011–2012:

| File | Isi | Jumlah baris |
|---|---|---|
| `data/day.csv` | Agregat penyewaan per hari | 731 |
| `data/hour.csv` | Agregat penyewaan per jam | 17.379 |
| `data/README.txt` | Deskripsi kolom dari pemilik dataset | – |

## 🔧 Alur Analisis

1. **Gathering Data** – memuat `day.csv` dan `hour.csv`.
2. **Assessing Data** – ditemukan beberapa masalah:
   - kolom `dteday` masih bertipe string;
   - nilai `humidity` = 0 (tidak realistis);
   - `hour.csv` kurang 165 baris dari seharusnya 17.544 (jam tanpa penyewaan tidak tercatat);
   - kolom numerik masih ternormalisasi (0–1) dan kolom kategorikal masih berupa kode angka.
3. **Cleaning Data** – mengubah tipe tanggal, memberi label musim/cuaca/hari, mengembalikan suhu, kelembapan, dan kecepatan angin ke satuan asli, mengimputasi humidity 0 dengan median bulanan, serta menambahkan jam yang hilang dengan jumlah sewa 0. Hasil akhir: 731 hari dan 17.544 jam. Data bersih disimpan di `dashboard/cleaned_day.csv` dan `dashboard/cleaned_hour.csv`.
4. **Exploratory Data Analysis** – agregasi per musim, cuaca, kombinasi musim × cuaca, korelasi, serta pola per jam berdasarkan tipe hari.
5. **Visualisasi & Explanatory Analysis** – menjawab kedua pertanyaan bisnis.
6. **Analisis Lanjutan** – clustering tanpa machine learning (manual grouping & binning): kelompok suhu, segmen waktu dalam sehari, dan tingkat permintaan harian (Rendah/Sedang/Tinggi).

## 📊 Temuan Utama

### Pertanyaan 1 – Musim dan cuaca

| Musim | Rata-rata sewa/hari |
|---|---|
| Fall | **5.644** (tertinggi) |
| Summer | 4.992 |
| Winter | 4.728 |
| Spring | **2.604** (terendah) |

| Cuaca | Rata-rata sewa/hari | Dibanding cerah |
|---|---|---|
| Clear | 4.877 | – |
| Mist/Cloudy | 4.036 | −17% |
| Light Snow/Rain | 1.803 | **−63%** |

- Urutan musim konsisten di 2011 maupun 2012, sehingga polanya bukan kebetulan.
- Kombinasi terendah adalah **Spring + hujan/salju ringan (935 sewa/hari)**; tertinggi adalah **Fall + cerah (5.878)**.
- Suhu adalah faktor terkuat (korelasi 0,63). Angin (−0,23) dan kelembapan (−0,11) berpengaruh kecil. Sewa naik hingga suhu hangat (±22–28°C), lalu stagnan.

### Pertanyaan 2 – Jam puncak

- **Hari kerja** punya dua puncak komuter: pukul **08.00 (473 sewa/jam)** dan **17.00 (524 sewa/jam)**.
- **Akhir pekan/libur** punya satu puncak landai di siang hari, pukul **12.00–14.00 (±365–373 sewa/jam)**.
- Rata-rata keseluruhan hampir sama (191,0 vs 180,4 sewa/jam, selisih 10,6 atau ±6%), tetapi pola per jamnya berlawanan: hari kerja unggul hingga +367 sewa pada pukul 08.00, akhir pekan unggul hingga +182 sewa pada pukul 14.00.
- Pagi dan sore menyumbang ±60% sewa hari kerja, sedangkan 47% sewa akhir pekan/libur terjadi di siang hari.
- Pukul **03.00–05.00** selalu paling sepi (< 10 sewa/jam) di kedua tipe hari.

## ✅ Kesimpulan

1. **Musim dan cuaca sangat menentukan permintaan.** Fall adalah musim paling ramai, Spring paling sepi (kurang dari separuh Fall). Hujan/salju ringan memangkas permintaan sekitar 63%, dan dampaknya paling terasa di musim yang memang sudah sepi.
2. **Pola jam berbeda total antara tipe hari.** Hari kerja didorong oleh komuter (puncak pagi dan sore), sedangkan akhir pekan/libur didorong oleh aktivitas rekreasi siang hari. Walau rata-rata hariannya mirip, kebutuhan operasional per jamnya sangat berbeda.

## 💡 Rekomendasi

1. **Jadwalkan perawatan saat permintaan rendah:** musim Spring dan pukul 03.00–05.00, bukan di musim Fall atau jam puncak.
2. **Distribusikan sepeda mengikuti jam puncak:** di hari kerja pastikan stasiun terisi sebelum 07.00–09.00 dan 16.00–19.00; di akhir pekan/libur fokus pada 11.00–15.00.
3. **Siapkan strategi hari hujan:** gunakan ramalan cuaca untuk menyesuaikan jumlah sepeda, dan uji coba promo (misalnya diskon tarif) untuk menjaga permintaan.
4. **Tambah kapasitas saat musim ramai:** siapkan sepeda cadangan dan staf lapangan tambahan menjelang Fall dan Summer.

## 🖥️ Dashboard

Dashboard Streamlit menampilkan:
- metrik ringkas (total sewa, rata-rata sewa per hari, jumlah hari);
- grafik rata-rata sewa per musim, per cuaca, dan heatmap musim × cuaca;
- pola sewa per jam serta porsi sewa per segmen waktu untuk hari kerja vs akhir pekan/libur;
- hasil binning suhu dan tingkat permintaan;
- kesimpulan dan rekomendasi.

Filter **rentang tanggal** dan **musim** di sidebar berlaku untuk seluruh grafik.

🔗 **Link deploy:** https://e948vt7i7qjnqfs9bvpmjs.streamlit.app/

## 📁 Struktur Repositori

```
submission_Fundamental-Analisis-Data/
├── dashboard/
│   ├── dashboard.py        # aplikasi Streamlit
│   ├── cleaned_day.csv     # data harian yang sudah dibersihkan
│   └── cleaned_hour.csv    # data per jam yang sudah dibersihkan
├── data/
│   ├── day.csv
│   ├── hour.csv
│   └── README.txt
├── notebook.ipynb          # proses analisis lengkap
├── requirements.txt
├── url.txt                 # link dashboard yang sudah dideploy
└── README.md
```

## ⚙️ Menjalankan Secara Lokal

### Setup Environment - Anaconda
```
conda create --name main-ds python=3.13
conda activate main-ds
pip install -r requirements.txt
```

### Setup Environment - Shell/Terminal
```
mkdir proyek_analisis_data
cd proyek_analisis_data
pipenv install
pipenv shell
pip install -r requirements.txt
```

### Menjalankan Dashboard Streamlit
Dari root repositori:
```
streamlit run dashboard/dashboard.py
```
Atau masuk ke folder `dashboard` terlebih dahulu:
```
cd dashboard
streamlit run dashboard.py
```

### Library yang Digunakan
`pandas`, `numpy`, `matplotlib`, `seaborn`, `streamlit` (versi lengkap ada di `requirements.txt`).
