from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st

st.set_page_config(page_title="Dashboard Bike Sharing", page_icon="🚲", layout="wide")
sns.set_theme(style="whitegrid")

BIRU, ORANGE, MUDA = "#1f5f8b", "#C23C47", "#b7cfe0"

SEASON_ORDER = ["Spring", "Summer", "Fall", "Winter"]
WEATHER_ORDER = ["Clear", "Mist/Cloudy", "Light Snow/Rain"]
TEMP_ORDER = ["Dingin (<15°C)", "Sejuk (15-22°C)", "Hangat (22-28°C)", "Panas (>28°C)"]
SEGMENT_ORDER = ["Dini hari (00-05)", "Pagi (06-09)", "Siang (10-15)",
                 "Sore (16-19)", "Malam (20-23)"]
DEMAND_ORDER = ["Tinggi", "Sedang", "Rendah"]
DAY_TYPE_COLOR = {"Working day": BIRU, "Weekend/Holiday": ORANGE}
DAY_TYPE_LABEL = {"Working day": "Hari kerja", "Weekend/Holiday": "Akhir pekan/libur"}

# ---------------------------------------------------------------- load data
@st.cache_data
def load_data():
    base = Path(__file__).parent
    day = pd.read_csv(base / "cleaned_day.csv", parse_dates=["dteday"])
    hour = pd.read_csv(base / "cleaned_hour.csv", parse_dates=["dteday"])
    return day, hour

# ---------------------------------------------------------------- helper func untuk membuat df
def create_season_df(df):
    s = df.groupby("season").total_rentals.mean()
    return s.sort_values(ascending=False)

def create_weather_df(df):
    s = df.groupby("weather").total_rentals.mean()
    return s.sort_values(ascending=False)

def create_season_weather_pivot(df):
    pivot = df.pivot_table(index="season", columns="weather",
                           values="total_rentals", aggfunc="mean")
    count = df.pivot_table(index="season", columns="weather",
                           values="total_rentals", aggfunc="count")
    rows = [s for s in SEASON_ORDER if s in pivot.index]
    cols = [w for w in WEATHER_ORDER if w in pivot.columns]
    return pivot.loc[rows, cols], count.loc[rows, cols]

def create_temp_df(df):
    s = df.groupby("temp_group").total_rentals.mean()
    return s.reindex([t for t in TEMP_ORDER if t in s.index])

def create_demand_df(df):
    ct = pd.crosstab(df["season"], df["demand_level"], normalize="index") * 100
    return ct.reindex(index=[s for s in SEASON_ORDER if s in ct.index],
                      columns=DEMAND_ORDER, fill_value=0)

def create_hourly_df(df):
    return df.groupby(["day_type", "hour"]).total_rentals.mean().reset_index()

def create_segment_share_df(df):
    total = df.groupby(["day_type", "time_segment"]).total_rentals.sum().unstack(0)
    total = total.reindex(SEGMENT_ORDER)
    return total / total.sum() * 100

# ---------------------------------------------------------------- helper func untuk membuat plot
def bar_colors(values):
    return [BIRU if v == values.max() else ORANGE if v == values.min() else MUDA
            for v in values]

def plot_bar(series, title):
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.bar(series.index, series.values, color=bar_colors(series))
    for i, v in enumerate(series.values):
        ax.text(i, v + series.max() * 0.02, f"{v:,.0f}", ha="center", fontsize=10)
    ax.set_title(title, fontsize=13, loc="left")
    ax.set_ylabel("Rata-rata sewa per hari")
    ax.set_ylim(0, series.max() * 1.15)
    ax.grid(axis="x", visible=False)
    sns.despine()
    fig.tight_layout()
    return fig

def show(fig):
    st.pyplot(fig)
    plt.close(fig)

# ---------------------------------------------------------------- load & filter
day_df, hour_df = load_data()

min_date = day_df["dteday"].min().date()
max_date = day_df["dteday"].max().date()

with st.sidebar:
    st.header("Filter")
    date_range = st.date_input("Rentang waktu", value=(min_date, max_date),
                               min_value=min_date, max_value=max_date)
    seasons = st.multiselect("Musim", SEASON_ORDER, default=SEASON_ORDER)
    st.caption("Filter berlaku untuk seluruh grafik. "
               "Sumber Data: Capital Bikeshare, Washington D.C., 2011-2012.")

if len(date_range) != 2:
    st.info("Pilih tanggal awal dan tanggal akhir pada filter rentang waktu.")
    st.stop()
if not seasons:
    st.warning("Pilih minimal satu musim pada filter.")
    st.stop()

start, end = (pd.Timestamp(d) for d in date_range)


def apply_filter(df):
    mask = df["dteday"].between(start, end) & df["season"].isin(seasons)
    return df[mask]

day_f, hour_f = apply_filter(day_df), apply_filter(hour_df)
if day_f.empty:
    st.warning("Tidak ada data pada filter yang dipilih. Ubah rentang waktu atau musim.")
    st.stop()

# ---------------------------------------------------------------- header
st.title("Dashboard Bike Sharing 🚲")
st.caption("Bagaimana pola penyewaan sepeda saat ini?")

c1, c2, c3 = st.columns(3)
c1.metric("Total sepeda yang disewa", f"{day_f.total_rentals.sum():,.0f}")
c2.metric("Rata-rata sewa per hari", f"{day_f.total_rentals.mean():,.0f}")
c3.metric("Jumlah hari", f"{len(day_f):,}")

# ---------------------------------------------------------------- pertanyaan 1
st.header("🌤️ Musim dan cuaca")
st.markdown("Pengaruh musim dan kondisi cuaca terhadap rata-rata sewa harian.")

season_df = create_season_df(day_f)
weather_df = create_weather_df(day_f)

col1, col2 = st.columns(2)
with col1:
    show(plot_bar(season_df, "Rata-rata sewa harian per musim"))
    if len(season_df) > 1:
        st.markdown(f"Musim **{season_df.index[0]}** paling ramai "
                    f"({season_df.iloc[0]:,.0f} sewa/hari), **{season_df.index[-1]}** "
                    f"paling sepi ({season_df.iloc[-1]:,.0f}).")
with col2:
    show(plot_bar(weather_df, "Rata-rata sewa harian per kondisi cuaca"))
    if {"Clear", "Light Snow/Rain"} <= set(weather_df.index):
        drop = 1 - weather_df["Light Snow/Rain"] / weather_df["Clear"]
        st.markdown(f"Hujan/salju ringan menurunkan sewa sekitar **{drop:.0%}** "
                    "dibanding hari cerah.")

pivot, count = create_season_weather_pivot(day_f)
fig, ax = plt.subplots(figsize=(9, 4))
sns.heatmap(pivot, annot=True, fmt=",.0f", cmap="Blues", ax=ax,
            cbar_kws={"label": "Rata-rata sewa per hari"})
ax.set_title("Rata-rata sewa harian per kombinasi musim dan cuaca", fontsize=13, loc="left")
ax.set_xlabel("")
ax.set_ylabel("")
fig.tight_layout()
show(fig)

with st.expander("Jumlah hari masing-masing kombinasi"):
    st.caption("Kombinasi dengan sedikit hari (terutama hujan/salju ringan) menghasilkan data "
               "yang kurang reliable. Tafsirkan angkanya sebagai trend/pola, bukan nilai pasti.")
    st.dataframe(count.fillna(0).astype(int))

# ---------------------------------------------------------------- pertanyaan 2
st.header("🕒 Jam puncak penyewaan")
st.markdown("Perbandingan pola rata-rata sewa per jam antara hari kerja dan akhir pekan/libur.")

hourly_df = create_hourly_df(hour_f)
cols = st.columns(2)
for col, tipe in zip(cols, ["Working day", "Weekend/Holiday"]):
    d = hourly_df[hourly_df["day_type"] == tipe]
    if d.empty:
        col.metric(f"Jam puncak {DAY_TYPE_LABEL[tipe].lower()}", "-")
    else:
        top = d.loc[d.total_rentals.idxmax()]
        col.metric(f"Jam puncak {DAY_TYPE_LABEL[tipe].lower()}", f"{int(top.hour):02d}.00",
                   delta=f"{top.total_rentals:,.0f} sewa per jam", delta_color="off")

fig, ax = plt.subplots(figsize=(11, 5))
for tipe, warna in DAY_TYPE_COLOR.items():
    d = hourly_df[hourly_df["day_type"] == tipe]
    if d.empty:
        continue
    ax.plot(d.hour, d.total_rentals, marker="o", linewidth=2.2, color=warna,
            label=DAY_TYPE_LABEL[tipe])
    if tipe == "Working day":
        pagi, sore = d[d.hour < 12], d[d.hour >= 12]
        puncak = [pagi.loc[pagi.total_rentals.idxmax()], sore.loc[sore.total_rentals.idxmax()]]
    else:
        puncak = [d.loc[d.total_rentals.idxmax()]]
    for r in puncak:
        ax.annotate(f"{int(r.hour):02d}.00\n{r.total_rentals:.0f}", (r.hour, r.total_rentals),
                    textcoords="offset points", xytext=(0, 10), ha="center",
                    fontsize=9, color=warna)
ax.set_title("Hari kerja memiliki dua puncak di jam komuter. Akhir pekan/libur memiliki satu puncak saat siang",
             fontsize=13, loc="left")
ax.set_xlabel("Jam")
ax.set_ylabel("Rata-rata sewa per jam")
ax.set_xticks(range(24))
ax.set_ylim(0, max(hourly_df.total_rentals.max() * 1.18, 10))
ax.legend(loc="upper left", frameon=False)
sns.despine()
fig.tight_layout()
show(fig)

share = create_segment_share_df(hour_f)
fig, ax = plt.subplots(figsize=(11, 4.5))
width = 0.38
for i, tipe in enumerate(["Working day", "Weekend/Holiday"]):
    if tipe not in share.columns:
        continue
    pos = [x + (i - 0.5) * width for x in range(len(share))]
    ax.bar(pos, share[tipe].values, width=width, color=DAY_TYPE_COLOR[tipe],
           label=DAY_TYPE_LABEL[tipe])
    for x, v in zip(pos, share[tipe].values):
        ax.text(x, v + 0.8, f"{v:.0f}%", ha="center", fontsize=9)
ax.set_xticks(range(len(share)))
ax.set_xticklabels(share.index)
ax.set_ylabel("Persentase dari total sewa (%)")
ax.set_title("Penyewaan di hari kerja didominasi pagi dan sore, akhir pekan didominasi siang",
             fontsize=13, loc="left")
ax.set_ylim(0, 55)
ax.legend(frameon=False)
ax.grid(axis="x", visible=False)
sns.despine()
fig.tight_layout()
show(fig)

# ---------------------------------------------------------------- binning opsional
st.subheader("📊 Binning berdasarkan suhu dan tingkat permintaan")
col1, col2 = st.columns(2)
with col1:
    temp_df = create_temp_df(day_f)
    show(plot_bar(temp_df, "Angka sewa cenderung naik sampai suhu hangat, stagnan di suhu panas"))
with col2:
    demand = create_demand_df(day_f)
    fig, ax = plt.subplots(figsize=(7, 4.5))
    demand.plot(kind="barh", stacked=True, ax=ax, width=0.7,
                color=[BIRU, MUDA, ORANGE])
    ax.set_title("Persentase hari menurut tingkat permintaan sewa", fontsize=13, loc="left")
    ax.set_xlabel("Persentase hari (%)")
    ax.set_ylabel("")
    ax.set_xlim(0, 100)
    ax.invert_yaxis()
    ax.legend(title="", loc="lower center", bbox_to_anchor=(0.5, -0.28), ncol=3, frameon=False)
    ax.grid(axis="y", visible=False)
    sns.despine()
    fig.tight_layout()
    show(fig)

st.caption("Tingkat permintaan dibagi menjadi tiga kelompok sama besar dari seluruh 731 hari: "
           "Rendah (<3.740 penyewaan), Sedang (3.744-5.312), Tinggi (>5.315 penyewaan).")

# ---------------------------------------------------------------- kesimpulan
st.header("🔎 Kesimpulan dan rekomendasi")
st.caption("Berdasarkan seluruh data 2011-2012, terlepas dari filter yang diterapkan.")
 
col1, col2 = st.columns(2)
with col1:
    st.subheader("Pengaruh musim dan cuaca")
    st.markdown(
        "- Fall adalah musim yang paling ramai (5.644 sewa/hari), Spring paling sepi (2.604), "
        "dengan pola yang sama di 2011 dan 2012.\n"
        "- Hujan/salju ringan menekan angka sewa sekitar 63% dibanding hari cerah "
        "(1.803 vs 4.877).\n"
        "- Sewa terendah: Spring dengan hujan/salju ringan (935 sewa/hari).\n"
        "- Sewa cenderung naik sampai suhu sekitar 22°C, lalu stagnan."
    )
with col2:
    st.subheader("Jam puncak")
    st.markdown(
        "- Hari kerja punya dua puncak: pukul 08.00 (473) dan 17.00 (524).\n"
        "- Akhir pekan/libur punya satu puncak saat siang, pukul 12.00-14.00 "
        "(sekitar 365-373 per jam).\n"
        "- Pagi dan sore menyumbang sekitar 60% sewa di hari kerja, sedangkan 47% "
        "sewa di akhir pekan/libur terjadi di siang hari.\n"
        "- Pukul 03.00-05.00 selalu sepi di kedua tipe hari."
    )

st.subheader("Rekomendasi")
st.markdown(
    "1. Jadwalkan perawatan sepeda di musim Spring dan pukul 03.00-05.00, bukan di musim ramai.\n"
    "2. Atur distribusi sepeda: Pada hari kerja, siapkan sepeda sebelum 07.00-09.00 dan "
    "16.00-19.00. Pada akhir pekan/libur, fokus di pukul 11.00-15.00.\n"
    "3. Gunakan ramalan cuaca untuk menyesuaikan jumlah sepeda yang disediakan di hari hujan, "
    "dan lakukan uji promo diskon untuk menjaga kestabilan permintaan.\n"
    "4. Siapkan sepeda cadangan dan tambah tim lapangan menjelang musim Fall dan Summer."
)

st.caption("Sumber data: Capital Bikeshare (Bike Sharing Dataset), 2011-2012.")