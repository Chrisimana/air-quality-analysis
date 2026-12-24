# Air Quality Analytics: Analisis Data & Dashboard Interaktif

Analisis polusi PM2.5 di 12 stasiun Beijing (Maret 2013 - Februari 2017): kapan, di mana, dan dalam cuaca seperti apa udara paling buruk?

🔗 **Dashboard:** https://chrisimana-air-quality-analysis.streamlit.app/

## Ringkasan Temuan

| # | Pertanyaan | Temuan utama |
|---|---|---|
| 1 | Perbandingan musim dan perubahan 2014-2016 | Musim dingin tertinggi (≈96 µg/m³), musim panas terendah (≈65). Turun ≈17% dari 2014 ke 2016. |
| 2 | Jam dan stasiun paling tercemar | Puncak ≈22:00, terendah ≈07:00. Dongsi tertinggi, Dingling terendah. |
| 3 | Kategori udara 2016 dan cuacanya | Buruk ≈36%, Baik ≈34%, Sedang ≈30%. Hari Buruk berangin lebih lemah. |

<p align="center">
  <img src="assets/01_pm25_musim_tahun.png" width="49%" alt="PM2.5 per musim">
  <img src="assets/02_pm25_jam_stasiun.png" width="49%" alt="PM2.5 per jam dan stasiun">
</p>

## Alur & Teknologi
- Data wrangling: gabung 12 file, cek missing value dan duplikat, interpolasi celah pendek
- EDA dan manual grouping (Baik / Sedang / Buruk)
- Python, pandas, NumPy, Matplotlib, Seaborn, Plotly, Streamlit

## Fitur Dashboard
Filter tanggal, stasiun, dan musim; KPI; tren musim dan tahun; pola jam; perbandingan stasiun; kategori udara dan cuaca.

## Struktur Repositori
```
├── dashboard.py
├── Proyek_Analisis_Data.ipynb
├── data/                  # 12 file CSV per stasiun
├── assets/                # gambar hasil notebook
├── .streamlit/config.toml
├── requirements.txt
├── url.txt
└── README.md
```

## Menjalankan Secara Lokal
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt jupyter
jupyter notebook Proyek_Analisis_Data.ipynb   # Run All
streamlit run dashboard.py
```

## Sumber Data
Beijing Multi-Site Air Quality Data (PRSA), UCI Machine Learning Repository.

## Lisensi

Kode pada repositori ini berlisensi [MIT](LICENSE.md). Model dilatih sendiri dalam proyek ini, tetapi pemakaiannya tetap mengikuti ketentuan sumber data yang digunakan.
