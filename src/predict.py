"""Loader model dan pipeline prediksi untuk halaman upload CSV."""
import json
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

from .config import METRICS_PATH, MODEL_DIR, TARGET, TRAIN_PATH


def model_file(name: str) -> Path:
    return MODEL_DIR / f"{name.lower().replace(' ', '_')}.joblib"


@st.cache_resource
def load_model(name: str):
    return joblib.load(model_file(name))


@st.cache_data
def load_metrics() -> dict:
    return json.loads(METRICS_PATH.read_text())


@st.cache_data
def load_train() -> pd.DataFrame:
    return pd.read_csv(TRAIN_PATH)


@st.cache_data
def expected_columns() -> list:
    return [c for c in load_train().columns if c not in ("Id", TARGET)]


def validate(df: pd.DataFrame):
    """Kembalikan (kolom_hilang, kolom_ekstra) relatif terhadap skema training."""
    expected = set(expected_columns())
    return sorted(expected - set(df.columns)), sorted(set(df.columns) - expected - {"Id", TARGET})


def run_pipeline(df: pd.DataFrame, model_name: str) -> pd.DataFrame:
    """Jalankan prediksi; kolom yang hilang diisi NaN (di-impute oleh pipeline)."""
    model = load_model(model_name)
    X = df.reindex(columns=expected_columns())
    out = pd.DataFrame({"Id": df["Id"] if "Id" in df else range(1, len(df) + 1)})
    out["PredictedSalePrice"] = model.predict(X).round(2)
    if TARGET in df:
        out["ActualSalePrice"] = df[TARGET].values
    return out


def clean_input(df: pd.DataFrame):
    """Validasi tipe data. Kembalikan (df_bersih, daftar_masalah).

    Kolom numerik yang berisi teks diubah menjadi NaN (lalu di-impute) dan dilaporkan.
    """
    issues = []
    train = load_train()
    df = df.copy()
    for c in expected_columns():
        if c in df.columns and pd.api.types.is_numeric_dtype(train[c]) and not pd.api.types.is_numeric_dtype(df[c]):
            coerced = pd.to_numeric(df[c], errors="coerce")
            bad = int((coerced.isna() & df[c].notna()).sum())
            if bad:
                issues.append(f"Kolom `{c}` harus numerik; {bad} nilai tidak valid dianggap kosong.")
            df[c] = coerced
    return df, issues
