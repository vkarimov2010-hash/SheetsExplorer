"""
Хранение текущего DataFrame в памяти (на одну сессию/пользователя).
"""
import pandas as pd
from typing import Optional

_current_df: Optional[pd.DataFrame] = None
_current_meta: Optional[dict] = None


def set_data(df: pd.DataFrame, file_type: str = ""):
    global _current_df, _current_meta
    _current_df = df
    _current_meta = {
        "file_type": file_type,
        "rows": len(df),
        "columns": list(df.columns),
    }


def get_data() -> Optional[pd.DataFrame]:
    return _current_df


def get_meta() -> Optional[dict]:
    return _current_meta


def has_data() -> bool:
    """True, если файл уже загружался (даже если таблица пустая)."""
    return _current_df is not None


def clear_data():
    """Сброс загруженных данных перед загрузкой следующего файла."""
    global _current_df, _current_meta
    _current_df = None
    _current_meta = None
