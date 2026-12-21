import streamlit as st

from src.sejarah import SejarahSearch
from src.ui import setup

setup("Demo Tanya Sejarah", ":material/history_edu:")
st.title("Demo: tanya sejarah kemerdekaan", anchor=False)
st.write("Ajukan pertanyaan tentang sejarah kemerdekaan Indonesia, dari VOC sampai KMB. Sistem mencari kalimat "
         "paling relevan di knowledge base dan menunjukkan sumbernya. Pertanyaan di luar topik akan ditolak.")
st.caption("Versi ringan dari proyek Chatbot RAG Sejarah Kemerdekaan: knowledge base yang sama, tetapi pencarian "
           "memakai TF-IDF dan tanpa LLM, sehingga tidak butuh API key. Versi lengkap dengan LLM ada di notebook.")


@st.cache_resource
def engine():
    return SejarahSearch()


search = engine()
EXAMPLES = ["Siapa ketua BPUPKI?", "Di mana naskah proklamasi dirumuskan?", "Apa isi Sumpah Pemuda?",
            "Siapa yang memimpin PDRI?", "Siapa pemenang Piala Dunia 2022?"]

cols = st.columns(len(EXAMPLES))
for col, q in zip(cols, EXAMPLES):
    if col.button(q, width="stretch"):
        st.session_state["sejarah_q"] = q

question = st.text_input("Pertanyaan", key="sejarah_q", placeholder="Contoh: Kapan VOC didirikan?")
if question.strip():
    result = search.answer(question)
    if not result["found"]:
        st.warning("Knowledge base tidak memuat jawaban untuk pertanyaan ini. Coba tanyakan peristiwa "
                   "sejarah kemerdekaan Indonesia antara 1602 dan 1949.")
    else:
        best, rest = result["hits"][0], result["hits"][1:]
        with st.container(border=True):
            st.markdown(f"#### {best['sentence']}")
            st.caption(f"Sumber: {best['title']}  (kemiripan {best['score']:.2f})")
        if rest:
            st.markdown("**Kalimat relevan lainnya**")
            for h in rest:
                st.markdown(f"- {h['sentence']}  \n  <span style='color:#5B6B7F;font-size:.85rem'>"
                            f"{h['title']}</span>", unsafe_allow_html=True)
        with st.expander(f"Baca dokumen lengkap: {best['title']}"):
            st.write(search.docs[best["doc_id"]]["text"])

with st.expander("Daftar topik di knowledge base"):
    st.markdown("\n".join(f"- {d['title']}" for d in search.docs.values()))
