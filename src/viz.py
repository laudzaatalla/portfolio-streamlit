"""Fungsi visualisasi (Plotly) untuk dataset dan performa model."""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def price_hist(df, log=False):
    s = np.log1p(df["SalePrice"]) if log else df["SalePrice"]
    fig = px.histogram(s, nbins=50, labels={"value": "log(1+SalePrice)" if log else "SalePrice"})
    fig.update_layout(showlegend=False, yaxis_title="Jumlah rumah", margin=dict(t=30))
    return fig


def feature_dist(df, col):
    if pd.api.types.is_numeric_dtype(df[col]):
        fig = px.histogram(df, x=col, nbins=40, marginal="box")
    else:
        counts = df[col].fillna("NA").value_counts().reset_index()
        counts.columns = [col, "count"]
        fig = px.bar(counts, x=col, y="count")
    fig.update_layout(margin=dict(t=30))
    return fig


def feature_vs_price(df, col):
    if pd.api.types.is_numeric_dtype(df[col]):
        fig = px.scatter(df, x=col, y="SalePrice", opacity=0.5, trendline="ols",
                         trendline_color_override="red")
    else:
        fig = px.box(df.assign(**{col: df[col].fillna("NA")}), x=col, y="SalePrice")
    fig.update_layout(margin=dict(t=30))
    return fig


def corr_heatmap(df, top_n=12):
    num = df.select_dtypes("number").drop(columns=["Id"], errors="ignore")
    top = num.corr()["SalePrice"].abs().sort_values(ascending=False).head(top_n).index
    corr = num[top].corr().round(2)
    fig = px.imshow(corr, text_auto=True, color_continuous_scale="RdBu_r", zmin=-1, zmax=1, aspect="auto")
    fig.update_layout(margin=dict(t=30), height=550)
    return fig


def missing_bar(df, top=15):
    miss = (df.isna().mean() * 100).sort_values(ascending=False)
    miss = miss[miss > 0].head(top).reset_index()
    miss.columns = ["Fitur", "% missing"]
    fig = px.bar(miss, x="% missing", y="Fitur", orientation="h")
    fig.update_layout(yaxis=dict(autorange="reversed"), margin=dict(t=30))
    return fig


def actual_vs_pred(actual, pred, title=""):
    lo, hi = min(min(actual), min(pred)), max(max(actual), max(pred))
    fig = go.Figure()
    fig.add_scatter(x=actual, y=pred, mode="markers", name="Rumah", opacity=0.6)
    fig.add_scatter(x=[lo, hi], y=[lo, hi], mode="lines", name="Prediksi sempurna",
                    line=dict(color="red", dash="dash"))
    fig.update_layout(title=title, xaxis_title="Harga aktual", yaxis_title="Harga prediksi", margin=dict(t=50))
    return fig


def residual_hist(actual, pred):
    resid = np.array(actual) - np.array(pred)
    fig = px.histogram(resid, nbins=40, labels={"value": "Residual (aktual - prediksi)"})
    fig.update_layout(showlegend=False, yaxis_title="Jumlah", margin=dict(t=30))
    return fig


def learning_curve_fig(lc):
    fig = go.Figure()
    fig.add_scatter(x=lc["sizes"], y=lc["train_rmse"], mode="lines+markers", name="Train RMSE")
    fig.add_scatter(x=lc["sizes"], y=lc["valid_rmse"], mode="lines+markers", name="CV RMSE")
    fig.update_layout(xaxis_title="Jumlah data latih", yaxis_title="RMSE", margin=dict(t=30))
    return fig


def importance_bar(fi):
    d = pd.DataFrame(fi["items"], columns=["Fitur", fi["kind"]])
    fig = px.bar(d, x=fi["kind"], y="Fitur", orientation="h")
    fig.update_layout(yaxis=dict(autorange="reversed"), margin=dict(t=30))
    return fig


def metrics_compare(metrics_by_model, metric):
    d = pd.DataFrame({"Model": list(metrics_by_model), metric: [m[metric] for m in metrics_by_model.values()]})
    return px.bar(d, x="Model", y=metric, text_auto=".3s")
