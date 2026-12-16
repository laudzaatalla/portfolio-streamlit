"""Komponen UI bersama: page config, CSS, dan sidebar."""
import streamlit as st

from .config import APP_TITLE, PROFILE

_CSS = """
<style>
.block-container {padding-top: 2rem; max-width: 1100px;}
.tag {display:inline-block; padding:2px 10px; margin:0 6px 6px 0; border-radius:12px;
      background:rgba(99,102,241,.15); color:#6366f1; font-size:.8rem; font-weight:600;}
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


def tags(items):
    st.markdown("".join(f"<span class='tag'>{t}</span>" for t in items), unsafe_allow_html=True)
