"""Halaman utama: My Portfolio with Streamlit."""
import streamlit as st

from src.config import APP_TITLE, CATEGORIES, PROFILE, PROJECTS
from src.ui import setup

setup("Home", ":material/home:")

st.title(APP_TITLE)
st.subheader(f"{PROFILE['name']} · {PROFILE['headline']}")

st.markdown(
    """
Selamat datang! Aplikasi ini adalah portofolio interaktif saya yang dibangun dengan **Streamlit**.
Gunakan menu di sidebar untuk berpindah halaman:

- **About Me**: latar belakang pendidikan, pengalaman, dan keahlian saya.
- **My Projects**: proyek Data Science, Machine Learning, NLP/GenAI, Computer Vision, dan MLOps yang pernah saya kerjakan.
- **Prediction**: unggah file CSV rumah, jalankan pipeline, dan lihat prediksi harga dari model terlatih.
- **Visualizations**: eksplorasi dataset dan bandingkan performa model secara interaktif.
"""
)

c1, c2, c3 = st.columns(3)
c1.metric("Proyek ditampilkan", len(PROJECTS))
c2.metric("Bidang", len({p["category"] for p in PROJECTS}))
c3.metric("Model demo terlatih", "3")

st.markdown("**Bidang:** " + " · ".join(
    f"{c} ({sum(p['category'] == c for p in PROJECTS)})" for c in CATEGORIES))

st.info("Demo prediksi dan visualisasi memakai dataset **House Prices: Advanced Regression Techniques** dari Kaggle.")
