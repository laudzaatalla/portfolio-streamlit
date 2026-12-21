import pandas as pd
import streamlit as st

from src.config import TEST_PATH
from src.predict import clean_input, load_metrics, run_pipeline, validate
from src.ui import setup

setup("Prediction", ":material/query_stats:")
st.title("House Price Prediction", anchor=False)
st.write("Unggah file CSV berisi data rumah (format sama seperti `test.csv` Kaggle), pilih model, "
         "lalu tekan tombol untuk menjalankan pipeline prediksi.")

metrics = load_metrics()
model_name = st.sidebar.selectbox("Model", list(metrics["models"]), index=2)

source = st.radio("Sumber data", ["Upload CSV", "Pakai contoh test.csv"], horizontal=True)
df = None
if source == "Upload CSV":
    up = st.file_uploader("Pilih file CSV", type="csv")
    if up is not None:
        try:
            df = pd.read_csv(up)
        except Exception as e:
            st.error(f"File tidak bisa dibaca sebagai CSV: {e}")
else:
    df = pd.read_csv(TEST_PATH)

if df is not None and df.empty:
    st.error("File CSV kosong (tidak ada baris data).")
    df = None
if df is not None:
    df, type_issues = clean_input(df)
    for msg in type_issues:
        st.warning(msg)
if df is not None:
    st.success(f"Data dimuat: {len(df):,} baris, {df.shape[1]} kolom.")
    st.dataframe(df.head(10), width="stretch")

    missing, extra = validate(df)
    if len(missing) > 20:
        st.error(f"Format tidak sesuai: {len(missing)} kolom wajib tidak ditemukan "
                 f"(contoh: {', '.join(missing[:5])}). Gunakan format seperti test.csv.")
        df = None
    elif missing:
        st.warning(f"Kolom hilang akan diisi otomatis oleh imputer: {', '.join(missing)}")
    if extra:
        st.caption(f"Kolom tambahan diabaikan: {', '.join(extra)}")

if df is not None:
    if st.button("Jalankan prediksi", type="primary"):
        with st.spinner("Menjalankan pipeline..."):
            st.session_state["result"] = run_pipeline(df, model_name)
            st.session_state["result_model"] = model_name

if "result" in st.session_state:
    res = st.session_state["result"]
    st.subheader(f"Hasil prediksi ({st.session_state['result_model']})", anchor=False)
    c1, c2, c3 = st.columns(3)
    c1.metric("Jumlah rumah", f"{len(res):,}")
    c2.metric("Rata-rata prediksi", f"${res['PredictedSalePrice'].mean():,.0f}")
    c3.metric("Rentang", f"${res['PredictedSalePrice'].min():,.0f} - ${res['PredictedSalePrice'].max():,.0f}")
    st.dataframe(res.style.format({c: "${:,.0f}" for c in res.columns if c != "Id"}), width="stretch")
    if "ActualSalePrice" in res:
        err = (res["PredictedSalePrice"] - res["ActualSalePrice"]).abs().mean()
        st.caption(f"File berisi SalePrice, MAE terhadap data upload: ${err:,.0f}")
    st.download_button("Unduh hasil (CSV)", res.to_csv(index=False).encode(), "predictions.csv", "text/csv")
