import streamlit as st

from src.config import ASSETS_DIR, PROJECTS
from src.ui import setup, tags

setup("My Projects", ":material/folder_open:")
st.title("My Projects")
st.write("Beberapa proyek yang pernah saya kerjakan. Klik tombol pada tiap kartu untuk melihat detailnya.")

all_tags = sorted({t for p in PROJECTS for t in p["tags"]})
chosen = st.multiselect("Filter berdasarkan topik", all_tags)
shown = [p for p in PROJECTS if not chosen or set(chosen) & set(p["tags"])]

for row_start in range(0, len(shown), 2):
    cols = st.columns(2)
    for col, proj in zip(cols, shown[row_start:row_start + 2]):
        with col.container(border=True):
            img = ASSETS_DIR / proj["image"]
            if img.exists():
                st.image(str(img), width="stretch")
            st.subheader(proj["title"])
            st.write(proj["description"])
            tags(proj["tags"])
            if proj.get("link"):
                st.link_button("Buka repositori / demo", proj["link"])
            open_key = f"open_{proj['title']}"

            def _toggle(k=open_key):
                st.session_state[k] = not st.session_state.get(k, False)

            st.button("Lihat detail", key=f"btn_{proj['title']}", on_click=_toggle)
            if st.session_state.get(open_key):
                st.info(proj["details"])
if not shown:
    st.warning("Tidak ada proyek dengan topik tersebut.")