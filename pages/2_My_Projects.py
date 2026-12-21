import streamlit as st

from src.config import ASSETS_DIR, CATEGORIES, PROJECTS
from src.ui import category_label, setup, tags

setup("My Projects", ":material/folder_open:")
st.title("My Projects", anchor=False)
st.write("Proyek Data Science dan Machine Learning yang saya kerjakan selama bootcamp Dibimbing, "
         "dikelompokkan per bidang. Klik tombol pada tiap kartu untuk melihat detail dan hasilnya.")

all_tags = sorted({t for p in PROJECTS for t in p["tags"]})
chosen = st.multiselect("Filter berdasarkan topik", all_tags)


def render(projects, key_prefix):
    shown = [p for p in projects if not chosen or set(chosen) & set(p["tags"])]
    if not shown:
        st.warning("Tidak ada proyek dengan topik tersebut.")
        return
    for row_start in range(0, len(shown), 2):
        cols = st.columns(2)
        for col, proj in zip(cols, shown[row_start:row_start + 2]):
            with col.container(border=True):
                img = ASSETS_DIR / proj["image"] if proj.get("image") else None
                if img and img.exists():
                    st.image(str(img), width="stretch")
                category_label(proj["category"])
                st.subheader(proj["title"], anchor=False)
                st.write(proj["description"])
                tags(proj["tags"])
                if proj.get("link"):
                    st.link_button("Buka di GitHub", proj["link"])
                open_key = f"open_{key_prefix}_{proj['title']}"

                def _toggle(k=open_key):
                    st.session_state[k] = not st.session_state.get(k, False)

                st.button("Lihat detail", key=f"btn_{key_prefix}_{proj['title']}", on_click=_toggle)
                if st.session_state.get(open_key):
                    st.info(proj["details"])


groups = {c: [p for p in PROJECTS if p["category"] == c] for c in CATEGORIES}
labels = [f"Semua ({len(PROJECTS)})"] + [f"{c} ({len(ps)})" for c, ps in groups.items() if ps]
tabs = st.tabs(labels)
with tabs[0]:
    render(PROJECTS, "all")
for tab, (cat, projs) in zip(tabs[1:], [(c, ps) for c, ps in groups.items() if ps]):
    with tab:
        render(projs, cat)
