from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Air Quality Dashboard", page_icon="🌫️", layout="wide")
SEASONS = ["Dingin", "Semi", "Panas", "Gugur"]
CATS = ["Baik", "Sedang", "Buruk"]
COLORS = {"Baik": "#54A24B", "Sedang": "#EECA3B", "Buruk": "#E45756"}


@st.cache_data
def load_data():
    files = sorted((Path(__file__).parent / "data").glob("PRSA_Data_*.csv"))
    if not files:
        return None
    df = pd.concat(map(pd.read_csv, files), ignore_index=True)
    df["datetime"] = pd.to_datetime(df[["year", "month", "day", "hour"]])
    df = df.sort_values(["station", "datetime"]).reset_index(drop=True)
    num = ["PM2.5", "TEMP", "WSPM", "RAIN"]
    df[num] = df.groupby("station")[num].transform(lambda s: s.interpolate(limit=6, limit_area="inside"))
    df["date"] = df["datetime"].dt.normalize()
    df["season"] = df["month"].map(lambda m: SEASONS[(m % 12) // 3])
    return df[["station", "date", "year", "hour", "season"] + num]


data = load_data()
if data is None:
    st.error("Data tidak ditemukan. Letakkan 12 file PRSA_Data_*.csv di folder `data/`.")
    st.stop()

st.sidebar.header("Filter Dashboard")
lo, hi = data["date"].min().date(), data["date"].max().date()
dates = st.sidebar.date_input("Rentang waktu", (lo, hi), min_value=lo, max_value=hi)
stations = st.sidebar.multiselect("Stasiun", sorted(data["station"].unique()), sorted(data["station"].unique()))
seasons = st.sidebar.multiselect("Musim", SEASONS, SEASONS)
if len(dates) != 2 or not stations or not seasons:
    st.info("Lengkapi rentang tanggal, stasiun, dan musim di sidebar.")
    st.stop()

f = data[data["date"].between(*map(pd.Timestamp, dates))
         & data["station"].isin(stations) & data["season"].isin(seasons)]
day = f.groupby(["station", "date", "season"], as_index=False)[["PM2.5", "TEMP", "WSPM", "RAIN"]].mean()
day = day.dropna(subset=["PM2.5"])
if day.empty:
    st.warning("Tidak ada data pada filter ini.")
    st.stop()
day["kategori"] = pd.cut(day["PM2.5"], [-np.inf, 35, 75, np.inf], labels=CATS)
day["year"] = day["date"].dt.year

st.title("Air Quality Dashboard Beijing")
st.caption(f"PM2.5 dari {dates[0]:%d %b %Y} sampai {dates[1]:%d %b %Y}")
k1, k2, k3 = st.columns(3)
k1.metric("Rata-rata PM2.5", f"{day['PM2.5'].mean():.1f} µg/m³")
k2.metric("Puncak rata-rata harian", f"{day['PM2.5'].max():.0f} µg/m³")
k3.metric("Hari-stasiun Buruk", f"{(day['kategori'] == 'Buruk').mean():.0%}")


def bar(table, x, y, **kw):
    st.plotly_chart(px.bar(table, x=x, y=y, labels={"PM2.5": "PM2.5 (µg/m³)"}, **kw))


st.header("1. Tren musim dan tahun")
season = day.groupby("season")["PM2.5"].mean().reindex(SEASONS).dropna().reset_index()
c1, c2 = st.columns(2)
with c1:
    bar(season, "season", "PM2.5")
with c2:
    bar(day.groupby("year")["PM2.5"].mean().reset_index(), "year", "PM2.5")
    st.caption("Tahun 2013 dan 2017 tidak penuh, jadi jangan dibandingkan langsung.")
st.info(f"Tertinggi: musim **{season.loc[season['PM2.5'].idxmax(), 'season']}**. "
        f"Terendah: musim **{season.loc[season['PM2.5'].idxmin(), 'season']}**.")

st.header("2. Pola jam dan stasiun")
hourly = f.groupby("hour")["PM2.5"].mean().reset_index()
st.plotly_chart(px.line(hourly, x="hour", y="PM2.5", markers=True))
station = day.groupby("station")["PM2.5"].mean().sort_values().reset_index()
bar(station, "PM2.5", "station", orientation="h")
st.info(f"Puncak pukul **{int(hourly.loc[hourly['PM2.5'].idxmax(), 'hour']):02d}:00**. "
        f"Stasiun tertinggi: **{station.iloc[-1]['station']}**, terendah: **{station.iloc[0]['station']}**.")

st.header("3. Kategori kualitas udara dan cuaca")
count = day["kategori"].value_counts().reindex(CATS).rename_axis("kategori").reset_index(name="hari")
c1, c2 = st.columns(2)
with c1:
    bar(count, "kategori", "hari", color="kategori", color_discrete_map=COLORS)
with c2:
    st.plotly_chart(px.box(day, x="kategori", y="WSPM", color="kategori", color_discrete_map=COLORS,
                           category_orders={"kategori": CATS}, labels={"WSPM": "Angin (m/s)"}))
st.dataframe(day.groupby("kategori", observed=False)[["TEMP", "WSPM", "RAIN"]].mean().round(2))
st.info(f"Korelasi harian PM2.5 dengan kecepatan angin: **{day['PM2.5'].corr(day['WSPM']):+.2f}**. "
        "Korelasi tidak membuktikan sebab-akibat.")
st.caption("Kategori: Baik ≤ 35, Sedang ≤ 75, Buruk > 75 µg/m³. © 2026 Christian Imanuel Admojo")
