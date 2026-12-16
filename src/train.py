"""Latih semua model, hitung metrik, simpan artefak ke models/.

Jalankan:  python -m src.train
"""
import json

import joblib
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import cross_val_score, learning_curve, train_test_split

from .config import METRICS_PATH, MODEL_DIR, RANDOM_STATE, TARGET, TRAIN_PATH
from .modeling import get_models, make_pipeline


def evaluate(y_true, y_pred) -> dict:
    return {
        "RMSE": float(np.sqrt(mean_squared_error(y_true, y_pred))),
        "MAE": float(mean_absolute_error(y_true, y_pred)),
        "R2": float(r2_score(y_true, y_pred)),
        "RMSLE": float(np.sqrt(mean_squared_error(np.log1p(y_true), np.log1p(y_pred)))),
    }


def feature_importance(fitted, top=15) -> list:
    pipe = fitted.regressor_
    names = pipe.named_steps["prep"].get_feature_names_out()
    model = pipe.named_steps["model"]
    if hasattr(model, "feature_importances_"):
        values, kind = model.feature_importances_, "importance"
    else:
        values, kind = np.abs(model.coef_), "|koefisien|"
    order = np.argsort(values)[::-1][:top]
    clean = [n.split("__", 1)[-1] for n in names[order]]
    return {"kind": kind, "items": [[c, float(values[i])] for c, i in zip(clean, order)]}


def main():
    MODEL_DIR.mkdir(exist_ok=True)
    df = pd.read_csv(TRAIN_PATH)
    X, y = df.drop(columns=[TARGET]), df[TARGET]
    X_tr, X_va, y_tr, y_va = train_test_split(X, y, test_size=0.2, random_state=RANDOM_STATE)

    results = {"n_train": len(X_tr), "n_valid": len(X_va), "models": {}}
    for name, est in get_models().items():
        print(f"== {name}")
        pipe = make_pipeline(est)
        pipe.fit(X_tr, y_tr)
        pred = pipe.predict(X_va)
        metrics = evaluate(y_va, pred)

        cv = cross_val_score(make_pipeline(clone(est)), X, y, cv=5,
                             scoring="neg_root_mean_squared_error", n_jobs=1)
        metrics["CV_RMSE_mean"], metrics["CV_RMSE_std"] = float(-cv.mean()), float(cv.std())

        sizes, tr_sc, va_sc = learning_curve(
            make_pipeline(clone(est)), X, y, cv=3, train_sizes=np.linspace(0.2, 1.0, 5),
            scoring="neg_root_mean_squared_error", random_state=RANDOM_STATE, shuffle=True)

        # Model final untuk deployment dilatih ulang pada seluruh data train
        final = make_pipeline(clone(est)).fit(X, y)
        joblib.dump(final, MODEL_DIR / f"{name.lower().replace(' ', '_')}.joblib", compress=3)

        results["models"][name] = {
            "metrics": metrics,
            "valid_actual": y_va.tolist(),
            "valid_pred": [float(p) for p in pred],
            "learning_curve": {
                "sizes": sizes.tolist(),
                "train_rmse": (-tr_sc.mean(axis=1)).tolist(),
                "valid_rmse": (-va_sc.mean(axis=1)).tolist(),
            },
            "feature_importance": feature_importance(final),
        }
        print({k: round(v, 4) for k, v in metrics.items()})

    METRICS_PATH.write_text(json.dumps(results))
    print("Selesai. Artefak tersimpan di", MODEL_DIR)


if __name__ == "__main__":
    main()
