import pandas as pd
import streamlit as st

from src import viz
from src.predict import load_metrics, load_train
from src.ui import setup

setup("Visualizations", ":material/bar_chart:")
st.title("Visualisasi Data dan Model", anchor=False)

df, metrics = load_train(), load_metrics()
tab_data, tab_model = st.tabs(["Dataset", "Performa Model"])

with tab_data:
    st.caption(f"Dataset train: {df.shape[0]:,} baris, {df.shape[1]} kolom")
    c1, c2 = st.columns(2)
    log = c1.toggle("Skala log pada distribusi harga")
    c1.plotly_chart(viz.price_hist(df, log), width="stretch")
    c2.markdown("**Korelasi fitur numerik teratas dengan SalePrice**")
    top_n = c2.slider("Jumlah fitur", 5, 20, 12)
    c2.plotly_chart(viz.corr_heatmap(df, top_n), width="stretch")

    st.markdown("#### Jelajahi fitur")
    feats = [c for c in df.columns if c not in ("Id", "SalePrice")]
    col = st.selectbox("Pilih fitur", feats, index=feats.index("GrLivArea"))
    a, b = st.columns(2)
    a.markdown("**Distribusi**")
    a.plotly_chart(viz.feature_dist(df, col), width="stretch")
    b.markdown("**Hubungan dengan harga**")
    b.plotly_chart(viz.feature_vs_price(df, col), width="stretch")

    st.markdown("#### Data yang hilang")
    st.plotly_chart(viz.missing_bar(df), width="stretch")

with tab_model:
    names = list(metrics["models"])
    st.markdown("#### Perbandingan model")
    table = pd.DataFrame({n: m["metrics"] for n, m in metrics["models"].items()}).T
    table = table[["RMSE", "MAE", "R2", "RMSLE", "CV_RMSE_mean", "CV_RMSE_std"]]
    st.dataframe(table.style.format("{:,.3f}", subset=["R2", "RMSLE"]).format("{:,.0f}", subset=["RMSE", "MAE", "CV_RMSE_mean", "CV_RMSE_std"])
                 .highlight_min(axis=0, subset=["RMSE", "MAE", "RMSLE", "CV_RMSE_mean"], color="#14532d")
                 .highlight_max(axis=0, subset=["R2"], color="#14532d"), width="stretch")
    st.caption(f"Metrik pada data validasi hold-out ({metrics['n_valid']} rumah, 20%). "
               "CV_RMSE: rata-rata dan simpangan baku 5-fold cross validation.")
    metric = st.selectbox("Bandingkan metrik", ["RMSE", "MAE", "R2", "RMSLE"])
    st.plotly_chart(viz.metrics_compare({n: m["metrics"] for n, m in metrics["models"].items()}, metric),
                    width="stretch")

    st.markdown("#### Detail satu model")
    choice = st.selectbox("Pilih model untuk divisualisasikan", names, index=names.index("Gradient Boosting"))
    m = metrics["models"][choice]
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("RMSE", f"${m['metrics']['RMSE']:,.0f}")
    k2.metric("MAE", f"${m['metrics']['MAE']:,.0f}")
    k3.metric("R²", f"{m['metrics']['R2']:.3f}")
    k4.metric("RMSLE", f"{m['metrics']['RMSLE']:.3f}")

    l, r = st.columns(2)
    l.markdown("**Aktual vs prediksi**")
    l.plotly_chart(viz.actual_vs_pred(m["valid_actual"], m["valid_pred"]), width="stretch")
    r.markdown("**Distribusi residual**")
    r.plotly_chart(viz.residual_hist(m["valid_actual"], m["valid_pred"]), width="stretch")
    l2, r2 = st.columns(2)
    l2.markdown("**Learning curve**")
    l2.plotly_chart(viz.learning_curve_fig(m["learning_curve"]), width="stretch")
    r2.markdown("**Fitur terpenting**")
    r2.plotly_chart(viz.importance_bar(m["feature_importance"]), width="stretch")
