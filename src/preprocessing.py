"""Feature engineering dan pipeline preprocessing."""
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer, make_column_selector
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Tambah fitur turunan. Fungsi level-modul agar bisa di-pickle."""
    df = df.copy()
    df = df.drop(columns=["Id", "SalePrice"], errors="ignore")
    # MSSubClass adalah kode kategori, bukan angka kontinu
    if "MSSubClass" in df:
        df["MSSubClass"] = df["MSSubClass"].astype(str)

    def col(name):
        return df[name].fillna(0) if name in df else 0

    df["TotalSF"] = col("TotalBsmtSF") + col("1stFlrSF") + col("2ndFlrSF")
    df["TotalBath"] = col("FullBath") + 0.5 * col("HalfBath") + col("BsmtFullBath") + 0.5 * col("BsmtHalfBath")
    if {"YrSold", "YearBuilt"} <= set(df.columns):
        df["HouseAge"] = df["YrSold"] - df["YearBuilt"]
    if {"YrSold", "YearRemodAdd"} <= set(df.columns):
        df["RemodAge"] = df["YrSold"] - df["YearRemodAdd"]
    df["TotalPorchSF"] = (col("OpenPorchSF") + col("EnclosedPorch") + col("3SsnPorch")
                          + col("ScreenPorch") + col("WoodDeckSF"))
    df["HasPool"] = (col("PoolArea") > 0).astype(int)
    df["HasGarage"] = (col("GarageArea") > 0).astype(int)
    return df


class Winsorizer(BaseEstimator, TransformerMixin):
    """Potong nilai numerik ke persentil [lo, hi] hasil fit agar outlier tidak merusak model linear."""

    def __init__(self, lower=0.01, upper=0.99):
        self.lower, self.upper = lower, upper

    def fit(self, X, y=None):
        X = np.asarray(X, dtype=float)
        self.lo_ = np.nanquantile(X, self.lower, axis=0)
        self.hi_ = np.nanquantile(X, self.upper, axis=0)
        self.n_features_in_ = X.shape[1]
        return self

    def transform(self, X):
        return np.clip(np.asarray(X, dtype=float), self.lo_, self.hi_)

    def get_feature_names_out(self, input_features=None):
        return np.asarray(input_features, dtype=object)


def build_preprocessor() -> ColumnTransformer:
    numeric = Pipeline([
        ("impute", SimpleImputer(strategy="median")),
        ("clip", Winsorizer()),
        ("scale", StandardScaler()),
    ])
    categorical = Pipeline([
        # NaN pada kolom kategori umumnya berarti "fitur tidak ada" (lihat data_description.txt)
        ("impute", SimpleImputer(strategy="constant", fill_value="None")),
        ("onehot", OneHotEncoder(handle_unknown="ignore", min_frequency=5)),
    ])
    return ColumnTransformer([
        ("num", numeric, make_column_selector(dtype_include=np.number)),
        ("cat", categorical, make_column_selector(dtype_exclude=np.number)),
    ])
