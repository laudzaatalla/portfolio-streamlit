"""Komponen UI bersama: page config, CSS, sidebar, dan potongan HTML."""
from html import escape

import streamlit as st

from .config import APP_TITLE, CATEGORY_COLORS, PROFILE

_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Sans+Condensed:wght@500;600;700&display=swap');

:root {
  --ink: #E6ECF3;
  --muted: #A9B6C6;
  --rule: #34486A;
  --grid: #22334D;
  --head: 'IBM Plex Sans Condensed', 'Arial Narrow', sans-serif;
}
html, body, .stApp { font-family: 'IBM Plex Sans', system-ui, sans-serif; }
h1, h2, h3, h4 { font-family: var(--head) !important; color: var(--ink); letter-spacing: -0.01em; }
h1 { font-weight: 700 !important; }
.block-container { padding-top: 3.5rem; max-width: 1080px; }
p, li { line-height: 1.6; }

/* Hero: nama besar di atas kertas grafik, lalu grafik komposisi portofolio */
.hero {
  padding: 2.2rem 2rem 1.8rem;
  border: 1px solid var(--rule);
  border-radius: 6px;
  background-color: #1C2A40;
  background-image:
    linear-gradient(var(--grid) 1px, transparent 1px),
    linear-gradient(90deg, var(--grid) 1px, transparent 1px);
  background-size: 24px 24px;
}
.hero .hero-name {
  font-family: var(--head); font-weight: 700; color: var(--ink);
  font-size: clamp(2.4rem, 6vw, 4.2rem); line-height: 1.0; margin: 0;
}
.hero .hero-line { font-size: 1.15rem; color: var(--ink); max-width: 38em; margin: .9rem 0 1.6rem; }
.hero .hero-meta { color: var(--muted); font-size: .95rem; margin-top: -.9rem; margin-bottom: 1.6rem; }
.figure-title { font-family: var(--head); font-weight: 600; color: var(--ink); font-size: 1rem; margin-bottom: .45rem; }
.stack { display: flex; height: 34px; border-radius: 3px; overflow: hidden; background: var(--rule); }
.stack span { display: block; height: 100%; }
.legend { display: flex; flex-wrap: wrap; gap: .4rem 1.4rem; margin-top: .7rem; font-size: .92rem; color: var(--ink); }
.legend i { display: inline-block; width: 11px; height: 11px; border-radius: 2px; margin-right: .45rem; vertical-align: -1px; }
.legend b { font-weight: 600; margin-left: .3rem; }
@media (prefers-reduced-motion: no-preference) {
  .stack span { animation: grow .9s ease-out both; transform-origin: left; }
  @keyframes grow { from { transform: scaleX(0); } to { transform: scaleX(1); } }
}

/* Sorotan hasil: angka berwarna kategori */
.hl { border-left: 4px solid var(--c); padding: .2rem 0 .2rem 1rem; margin: .4rem 0 1rem; }
.hl-num { font-family: var(--head); font-weight: 700; font-size: 2.4rem; line-height: 1; color: color-mix(in srgb, var(--c) 65%, white); }
.hl-what { color: var(--ink); font-size: .95rem; margin: .35rem 0 .3rem; }
.hl-title { color: var(--muted); font-size: .88rem; }

/* Kartu proyek */
.cat { font-family: var(--head); font-weight: 600; font-size: .95rem; color: color-mix(in srgb, var(--c) 65%, white); margin-bottom: .1rem; }
.cat::before { content: ""; display: inline-block; width: 10px; height: 10px; border-radius: 2px;
               background: var(--c); margin-right: .45rem; }
/* Gambar grafik notebook berlatar putih: beri sudut agar rapi di latar navy */
[data-testid="stImage"] img { border-radius: 4px; }
.tag { display: inline-block; padding: 1px 9px; margin: 0 6px 6px 0; border-radius: 3px;
       border: 1px solid var(--rule); color: var(--muted); font-size: .8rem; }
div[data-testid="stVerticalBlockBorderWrapper"] { border-radius: 6px; }
div[data-testid="stVerticalBlockBorderWrapper"] h3 { font-size: 1.45rem !important; line-height: 1.2; padding-top: .2rem; }

/* Sembunyikan ikon link (anchor) otomatis di samping judul */
[data-testid="stHeaderActionElements"] { display: none !important; }

/* Sidebar */
section[data-testid="stSidebar"] h3 { font-family: var(--head) !important; }
a:focus-visible, button:focus-visible { outline: 2px solid #4C9BE8; outline-offset: 2px; }
</style>
"""


def setup(page_title: str, icon: str = ":material/person:"):
    st.set_page_config(page_title=f"{page_title} | {PROFILE['name']}", page_icon=icon, layout="wide")
    st.markdown(_CSS, unsafe_allow_html=True)
    with st.sidebar:
        st.markdown(f"### {PROFILE['name']}")
        st.caption(PROFILE["headline"])
        links = {k: v for k, v in PROFILE["links"].items() if v}
        for label, url in links.items():
            st.link_button(label, url if label != "Email" else f"mailto:{url}", width="stretch")
        st.divider()
        st.caption(APP_TITLE)


def html(markup: str):
    st.markdown(markup, unsafe_allow_html=True)


def tags(items):
    html("".join(f"<span class='tag'>{escape(t)}</span>" for t in items))


def category_label(category: str):
    color = CATEGORY_COLORS.get(category, "#A9B6C6")
    html(f"<div class='cat' style='--c:{color}'>{escape(category)}</div>")


def composition_chart(counts: dict):
    """Grafik batang bertumpuk: jumlah proyek per kategori."""
    total = sum(counts.values()) or 1
    bars = "".join(
        f"<span style='width:{n / total * 100:.2f}%;background:{CATEGORY_COLORS[c]}' title='{escape(c)}: {n}'></span>"
        for c, n in counts.items() if n)
    legend = "".join(
        f"<span><i style='background:{CATEGORY_COLORS[c]}'></i>{escape(c)}<b>{n}</b></span>"
        for c, n in counts.items() if n)
    return (f"<div class='figure-title'>{total} proyek, dikelompokkan per bidang</div>"
            f"<div class='stack' role='img' aria-label='Komposisi proyek per bidang'>{bars}</div>"
            f"<div class='legend'>{legend}</div>")
