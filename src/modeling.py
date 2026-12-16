"""Definisi model dan pipeline lengkap."""
from sklearn.compose import TransformedTargetRegressor
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer
import numpy as np

from .config import RANDOM_STATE
from .preprocessing import add_features, build_preprocessor


def get_models() -> dict:
    return {
        "Ridge Regression": Ridge(alpha=10.0),
        "Random Forest": RandomForestRegressor(
            n_estimators=150, min_samples_leaf=2, max_features=0.5,
            n_jobs=-1, random_state=RANDOM_STATE),
        "Gradient Boosting": GradientBoostingRegressor(
            n_estimators=400, learning_rate=0.05, max_depth=3,
            subsample=0.8, random_state=RANDOM_STATE),
    }


def make_pipeline(estimator) -> TransformedTargetRegressor:
    """Pipeline: fitur -> preprocessing -> model; target dilatih dalam skala log."""
    pipe = Pipeline([
        ("features", FunctionTransformer(add_features)),
        ("prep", build_preprocessor()),
        ("model", estimator),
    ])
    return TransformedTargetRegressor(regressor=pipe, func=np.log1p, inverse_func=np.expm1)
