import json

import joblib
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.churn import CATEGORICAL, CHURN_METRICS, CHURN_MODEL, FEATURES, LABELS, contributions, load_data, options
from src.ui import setup

setup("Demo Churn", ":material/person_remove:")
st.title("Demo: prediksi churn pelanggan", anchor=False)
st.write("Isi profil pelanggan telekomunikasi, lalu lihat seberapa besar kemungkinan dia berhenti berlangganan "
         "dan faktor apa yang paling memengaruhinya. Model ini melanjutkan analisis di proyek "
         "EDA Telco Customer Churn.")


@st.cache_resource
def load():
    return joblib.load(CHURN_MODEL), json.loads(CHURN_METRICS.read_text()), options(load_data())


model, metrics, opts = load()

PRESETS = {
    "Pelanggan baru, kontrak bulanan": dict(
        tenure=2, MonthlyCharges=85.0, Contract="Month-to-month", InternetService="Fiber optic",
        PaymentMethod="Electronic check", OnlineSecurity="No", TechSupport="No", PaperlessBilling="Yes",
        SeniorCitizen="No", Partner="No", Dependents="No"),
    "Pelanggan setia, kontrak 2 tahun": dict(
        tenure=60, MonthlyCharges=65.0, Contract="Two year", InternetService="DSL",
        PaymentMethod="Credit card (automatic)", OnlineSecurity="Yes", TechSupport="Yes", PaperlessBilling="No",
        SeniorCitizen="No", Partner="Yes", Dependents="Yes"),
}
if "churn_tenure" not in st.session_state:
    for k, v in PRESETS["Pelanggan baru, kontrak bulanan"].items():
        st.session_state[f"churn_{k}"] = v

st.caption("Contoh cepat:")
pc = st.columns(len(PRESETS))
for col, (name, values) in zip(pc, PRESETS.items()):
    if col.button(name, width="stretch"):
        for k, v in values.items():
            st.session_state[f"churn_{k}"] = v

left, right = st.columns([1, 1], gap="large")
with left:
    with st.container(border=True):
        st.slider(LABELS["tenure"], 0, 72, key="churn_tenure")
        st.slider(LABELS["MonthlyCharges"], 18.0, 120.0, step=0.5, key="churn_MonthlyCharges")
        a, b = st.columns(2)
        for i, c in enumerate(CATEGORICAL):
            (a if i % 2 == 0 else b).selectbox(LABELS[c], opts[c], key=f"churn_{c}")

row = pd.DataFrame([{f: st.session_state[f"churn_{f}"] for f in FEATURES}])
proba = float(model.predict_proba(row)[0, 1])
level, tone = (("Tinggi", "#D62728") if proba >= 0.6 else ("Sedang", "#FF7F0E") if proba >= 0.3
               else ("Rendah", "#2CA02C"))

with right:
    st.markdown(f"""<div class="hl" style="--c:{tone}">
        <div class="hl-num">{proba:.0%}</div>
        <div class="hl-what">kemungkinan pelanggan ini berhenti berlangganan. Risiko <b>{level}</b>.</div>
        </div>""", unsafe_allow_html=True)

    contrib = contributions(model, row).head(6).iloc[::-1]
    colors = ["#D62728" if v > 0 else "#2CA02C" for v in contrib["contrib"]]
    fig = go.Figure(go.Bar(x=contrib["contrib"], y=contrib["label"], orientation="h", marker_color=colors,
                           hovertemplate="%{y}: %{x:+.2f}<extra></extra>"))
    fig.update_layout(height=300, margin=dict(l=10, r=10, t=30, b=10),
                      title=dict(text="Faktor terbesar (merah menaikkan risiko, hijau menurunkan)", font_size=13),
                      xaxis_title="Pengaruh ke log-odds churn")
    st.plotly_chart(fig, width="stretch")

with st.expander("Tentang model ini"):
    st.markdown(
        f"Logistic regression dengan bobot kelas seimbang, dilatih pada dataset IBM Telco Customer Churn "
        f"({metrics['n_train']:,} pelanggan; {metrics['churn_rate']:.0%} di antaranya churn). "
        f"Pada {metrics['n_test']:,} pelanggan data uji: ROC-AUC **{metrics['roc_auc']:.3f}**, "
        f"recall **{metrics['recall']:.0%}**, precision **{metrics['precision']:.0%}**. "
        "Recall dibuat tinggi supaya lebih sedikit pelanggan berisiko yang terlewat, dengan konsekuensi "
        "lebih banyak alarm palsu. Pengaruh faktor dihitung dari koefisien model, jadi menunjukkan asosiasi, "
        "bukan sebab-akibat."
    )
