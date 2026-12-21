import streamlit as st

from src.config import PROFILE
from src.ui import setup

setup("About Me", ":material/person:")
st.title("About Me", anchor=False)

left, right = st.columns([2, 1])
with left:
    st.markdown(f"## {PROFILE['name']}")
    st.text(f"{PROFILE['headline']} | {PROFILE['location']}")
    st.markdown(PROFILE["summary"])

    st.markdown("### Pendidikan")
    for title, org, period in PROFILE["education"]:
        st.markdown(f"- **{title}**, {org} _({period})_")

    st.markdown("### Pengalaman")
    for title, org, period in PROFILE["experience"]:
        st.markdown(f"- **{title}**, {org} _({period})_")

with right:
    st.markdown("### Keahlian")
    for group, items in PROFILE["skills"].items():
        st.markdown(f"**{group}**")
        st.markdown("".join(f"`{s}` " for s in items))

links = {k: v for k, v in PROFILE["links"].items() if v}
if links:
    st.markdown("### Tautan")
    st.markdown(" | ".join(f"[{k}]({v if k != 'Email' else 'mailto:' + v})" for k, v in links.items()))
