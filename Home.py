"""Halaman utama portofolio."""
from html import escape

import streamlit as st

from src.config import CATEGORIES, CATEGORY_COLORS, HIGHLIGHTS, PROFILE, PROJECTS
from src.ui import composition_chart, html, setup

setup("Home", ":material/home:")

counts = {c: sum(p["category"] == c for p in PROJECTS) for c in CATEGORIES}
html(f"""
<div class="hero">
  <div class="hero-name">{escape(PROFILE['name'])}</div>
  <div class="hero-line">Saya membangun model machine learning dari data mentah sampai bisa dipakai:
  analisis data, NLP dan LLM, computer vision, hingga deployment dan monitoring.</div>
  <div class="hero-meta">{escape(PROFILE['headline'])}, {escape(PROFILE['location'])}</div>
  {composition_chart(counts)}
</div>
""")

st.header("Project preview", anchor=False)
by_title = {p["title"]: p for p in PROJECTS}
cols = st.columns(len(HIGHLIGHTS))
for col, (title, number, what) in zip(cols, HIGHLIGHTS):
    proj = by_title[title]
    color = CATEGORY_COLORS[proj["category"]]
    with col:
        html(f"""<div class="hl" style="--c:{color}">
          <div class="hl-num">{escape(number)}</div>
          <div class="hl-what">{escape(what)}</div>
          <div class="hl-title">{escape(title)}</div></div>""")
        if proj.get("link"):
            st.link_button("Lihat notebook", proj["link"])

st.header("Isi portofolio", anchor=False)
nav = st.columns(3)
with nav[0]:
    st.page_link("pages/2_My_Projects.py", label="Semua proyek")
    st.caption(f"{len(PROJECTS)} proyek dengan detail hasil dan link ke notebook.")
with nav[1]:
    st.page_link("pages/3_Prediction.py", label="Coba prediksi harga rumah")
    st.caption("Unggah CSV dan jalankan model yang sudah dilatih.")
with nav[2]:
    st.page_link("pages/4_Visualizations.py", label="Jelajahi data dan model")
    st.caption("Grafik interaktif dataset House Prices dan performa 3 model.")
demo = st.columns(2)
with demo[0]:
    st.page_link("pages/5_Demo_Churn.py", label="Demo: prediksi churn pelanggan")
    st.caption("Atur profil pelanggan dan lihat risiko churn beserta faktor penyebabnya.")
with demo[1]:
    st.page_link("pages/6_Demo_Tanya_Sejarah.py", label="Demo: tanya sejarah kemerdekaan")
    st.caption("Ajukan pertanyaan dan dapatkan jawaban dari knowledge base beserta sumbernya.")
st.page_link("pages/1_About_Me.py", label="Tentang saya: pendidikan, pengalaman, dan keahlian")
