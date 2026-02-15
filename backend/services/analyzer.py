"""
Анализ данных: describe, сводная таблица, типы колонок, пропуски.
"""
import pandas as pd
from typing import Any


def analyze(df: pd.DataFrame) -> dict[str, Any]:
    if df is None or df.empty:
        return {"error": "Нет данных"}

    result = {
        "dtypes": _dtypes_and_missing(df),
        "describe": _describe(df),
        "pivot": _pivot_or_grouped(df),
    }
    return result


def _dtypes_and_missing(df: pd.DataFrame) -> dict:
    """Типы колонок и количество пропусков."""
    out = {}
    for col in df.columns:
        missing = int(df[col].isna().sum())
        dtype = str(df[col].dtype)
        out[str(col)] = {"dtype": dtype, "missing": missing, "count": int(len(df) - missing)}
    return out


def _describe(df: pd.DataFrame) -> dict | None:
    """Базовая статистика для числовых колонок (describe)."""
    numeric = df.select_dtypes(include=["number"])
    if numeric.empty:
        return None
    desc = numeric.describe()
    return {
        col: {
            "count": _safe(desc[col].get("count")),
            "mean": _safe(desc[col].get("mean")),
            "std": _safe(desc[col].get("std")),
            "min": _safe(desc[col].get("min")),
            "25%": _safe(desc[col].get("25%")),
            "50%": _safe(desc[col].get("50%")),
            "75%": _safe(desc[col].get("75%")),
            "max": _safe(desc[col].get("max")),
        }
        for col in desc.columns
    }


def _safe(x: Any) -> Any:
    if x is None or (hasattr(x, "item") and pd.isna(x)):
        return None
    if hasattr(x, "item"):
        return x.item()
    return x


def _pivot_or_grouped(df: pd.DataFrame) -> dict | None:
    """Одна простая сводная: группировка по первой категориальной колонке с суммой числовых."""
    object_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()
    numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
    if not object_cols or not numeric_cols:
        return None
    group_col = object_cols[0]
    agg_col = numeric_cols[0]
    try:
        grouped = df.groupby(group_col, dropna=False)[agg_col].agg(["count", "sum", "mean"])
        grouped = grouped.reset_index()
        rows = []
        for _, r in grouped.iterrows():
            rows.append([_safe(r[c]) for c in grouped.columns])
        return {
            "group_column": group_col,
            "agg_column": agg_col,
            "rows": rows,
            "columns": list(grouped.columns),
        }
    except Exception:
        return None
