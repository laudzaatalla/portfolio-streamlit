"""Demo prediksi churn pelanggan Telco: pelatihan model dan inferensi.

Jalankan `python -m src.churn` untuk melatih ulang model dan menyimpan
models/churn_model.joblib serta models/churn_metrics.json.
"""
import json

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .config import DATA_DIR, MODEL_DIR, RANDOM_STATE

CHURN_DATA = DATA_DIR / "telco_churn.csv"
CHURN_MODEL = MODEL_DIR / "churn_model.joblib"
CHURN_METRICS = MODEL_DIR / "churn_metrics.json"

NUMERIC = ["tenure", "MonthlyCharges"]
CATEGORICAL = ["Contract", "InternetService", "PaymentMethod", "OnlineSecurity", "TechSupport",
               "PaperlessBilling", "SeniorCitizen", "Partner", "Dependents"]
FEATURES = NUMERIC + CATEGORICAL

# Label yang ramah dibaca untuk tiap fitur (dipakai di halaman demo).
LABELS = {
    "tenure": "Lama berlangganan (bulan)",
    "MonthlyCharges": "Tagihan bulanan (USD)",
    "Contract": "Jenis kontrak",
    "InternetService": "Layanan internet",
    "PaymentMethod": "Metode pembayaran",
    "OnlineSecurity": "Online Security",
    "TechSupport": "Tech Support",
    "PaperlessBilling": "Tagihan tanpa kertas",
    "SeniorCitizen": "Pelanggan lansia",
    "Partner": "Punya pasangan",
    "Dependents": "Punya tanggungan",
}


def load_data() -> pd.DataFrame:
    df = pd.read_csv(CHURN_DATA)
    df["SeniorCitizen"] = df["SeniorCitizen"].map({0: "No", 1: "Yes"})
    df["y"] = (df["Churn"] == "Yes").astype(int)
    return df


def build_pipeline() -> Pipeline:
    pre = ColumnTransformer([
        ("num", StandardScaler(), NUMERIC),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
    ])
    clf = LogisticRegression(max_iter=1000, class_weight="balanced", random_state=RANDOM_STATE)
    return Pipeline([("pre", pre), ("clf", clf)])


def train():
    df = load_data()
    X, y = df[FEATURES], df["y"]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=RANDOM_STATE)
    model = build_pipeline().fit(X_tr, y_tr)
    proba = model.predict_proba(X_te)[:, 1]
    pred = (proba >= 0.5).astype(int)
    metrics = {
        "n_train": int(len(X_tr)), "n_test": int(len(X_te)),
        "churn_rate": float(y.mean()),
        "roc_auc": float(roc_auc_score(y_te, proba)),
        "accuracy": float(accuracy_score(y_te, pred)),
        "precision": float(precision_score(y_te, pred)),
        "recall": float(recall_score(y_te, pred)),
        "f1": float(f1_score(y_te, pred)),
    }
    MODEL_DIR.mkdir(exist_ok=True)
    joblib.dump(model, CHURN_MODEL)
    CHURN_METRICS.write_text(json.dumps(metrics, indent=2))
    return metrics


def options(df: pd.DataFrame) -> dict:
    return {c: sorted(df[c].dropna().unique().tolist()) for c in CATEGORICAL}


def contributions(model: Pipeline, row: pd.DataFrame) -> pd.DataFrame:
    """Kontribusi tiap fitur ke log-odds churn (koefisien x nilai fitur setelah transformasi)."""
    pre, clf = model.named_steps["pre"], model.named_steps["clf"]
    x = pre.transform(row)
    x = x.toarray()[0] if hasattr(x, "toarray") else np.asarray(x)[0]
    names = pre.get_feature_names_out()
    contrib = x * clf.coef_[0]
    out = pd.DataFrame({"name": names, "contrib": contrib})
    out["feature"] = out["name"].str.split("__").str[1].str.split("_").str[0]
    out = out[out["contrib"] != 0].groupby("feature", as_index=False)["contrib"].sum()
    out["label"] = out["feature"].map(LABELS)
    return out.reindex(out["contrib"].abs().sort_values(ascending=False).index)


if __name__ == "__main__":
    print(json.dumps(train(), indent=2))
