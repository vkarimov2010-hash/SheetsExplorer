"""
Построение трёх диаграмм Plotly → PNG (base64).
1. Гистограмма — распределение числовой колонки или топ категорий.
2. Круговая — доли по категории или сгруппированные суммы.
3. Столбчатый/линейный — топ-N по метрике или зависимость.
"""
import base64
import io
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from typing import List, Dict, Any

# Для экспорта в PNG
import plotly.io as pio
pio.kaleido.scope.mathjax = None


def build_charts(df: pd.DataFrame) -> List[Dict[str, Any]]:
    if df is None or df.empty:
        return [_placeholder("Нет данных")]

    numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
    object_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()

    charts = []

    # 1. Гистограмма
    fig1 = _histogram(df, numeric_cols, object_cols)
    charts.append(_fig_to_item(fig1, "Распределение"))

    # 2. Круговая диаграмма
    fig2 = _pie(df, object_cols, numeric_cols)
    charts.append(_fig_to_item(fig2, "Доли"))

    # 3. Столбчатый график
    fig3 = _bar_or_line(df, object_cols, numeric_cols)
    charts.append(_fig_to_item(fig3, "Топ значений"))

    return charts


def _placeholder(title: str) -> Dict[str, Any]:
    return {"title": title, "image_base64": None}


def _fig_to_item(fig, title: str) -> Dict[str, Any]:
    if fig is None:
        return _placeholder(title)
    try:
        buf = io.BytesIO()
        fig.write_image(buf, format="png", scale=1.5, engine="kaleido")
        buf.seek(0)
        b64 = base64.b64encode(buf.read()).decode("utf-8")
        return {"title": title, "image_base64": b64}
    except Exception:
        return _placeholder(title)


def _histogram(df: pd.DataFrame, numeric_cols: List, object_cols: List):
    if numeric_cols:
        col = numeric_cols[0]
        fig = px.histogram(df, x=col, nbins=min(30, max(5, df[col].nunique())), title=f"Гистограмма: {col}")
        fig.update_layout(template="plotly_white", font=dict(family="Open Sans, sans-serif"))
        return fig
    if object_cols:
        col = object_cols[0]
        counts = df[col].value_counts().head(20).reset_index()
        counts.columns = [col, "count"]
        fig = px.bar(counts, x=col, y="count", title=f"Частота: {col}")
        fig.update_layout(template="plotly_white", font=dict(family="Open Sans, sans-serif"))
        return fig
    return None


def _pie(df: pd.DataFrame, object_cols: List, numeric_cols: List):
    if object_cols:
        col = object_cols[0]
        counts = df[col].value_counts().head(10)
        fig = go.Figure(data=[go.Pie(labels=counts.index.astype(str), values=counts.values, title=f"Доли: {col}")])
        fig.update_layout(template="plotly_white", font=dict(family="Open Sans, sans-serif"))
        return fig
    if numeric_cols and len(numeric_cols) >= 2:
        try:
            col1, col2 = numeric_cols[0], numeric_cols[1]
            n_unique = df[col2].nunique()
            if n_unique < 2:
                return None
            binned = pd.cut(df[col2], bins=min(8, max(2, n_unique)))
            agg = df.groupby(binned, observed=True)[col1].sum()
            if agg.empty:
                return None
            fig = go.Figure(data=[go.Pie(labels=[str(x) for x in agg.index], values=agg.values, title=f"Сумма {col1} по {col2}")])
            fig.update_layout(template="plotly_white", font=dict(family="Open Sans, sans-serif"))
            return fig
        except Exception:
            return None
    return None


def _bar_or_line(df: pd.DataFrame, object_cols: List, numeric_cols: List):
    if object_cols and numeric_cols:
        cat_col = object_cols[0]
        num_col = numeric_cols[0]
        agg = df.groupby(cat_col, dropna=False)[num_col].sum().sort_values(ascending=False).head(15)
        agg = agg.reset_index()
        fig = px.bar(agg, x=cat_col, y=num_col, title=f"Топ: {num_col} по {cat_col}")
        fig.update_layout(template="plotly_white", font=dict(family="Open Sans, sans-serif"), xaxis_tickangle=-45)
        return fig
    if numeric_cols and len(numeric_cols) >= 2:
        fig = px.scatter(df.head(100), x=numeric_cols[0], y=numeric_cols[1], title=f"{numeric_cols[0]} vs {numeric_cols[1]}")
        fig.update_layout(template="plotly_white", font=dict(family="Open Sans, sans-serif"))
        return fig
    if numeric_cols:
        fig = px.bar(x=range(len(df.head(20))), y=df[numeric_cols[0]].head(20), title=numeric_cols[0])
        fig.update_layout(template="plotly_white", font=dict(family="Open Sans, sans-serif"))
        return fig
    return None
