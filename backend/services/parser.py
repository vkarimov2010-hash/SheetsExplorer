"""
Загрузка таблиц из XLSX, CSV, PDF в pandas DataFrame.
"""
import pandas as pd
from pathlib import Path
from typing import Tuple


def parse_file(file_path: str | Path) -> Tuple[pd.DataFrame, str]:
    """
    Определяет тип файла по расширению и парсит в DataFrame.
    Returns:
        (DataFrame, file_type: "xlsx" | "csv" | "pdf")
    """
    path = Path(file_path)
    suffix = path.suffix.lower()
    if suffix == ".xlsx" or (suffix == ".xls"):
        return _parse_xlsx(path), "xlsx"
    if suffix == ".csv":
        return _parse_csv(path), "csv"
    if suffix == ".pdf":
        return _parse_pdf(path), "pdf"
    raise ValueError(f"Неподдерживаемый формат: {suffix}. Используйте .xlsx, .csv или .pdf.")


def _parse_xlsx(path: Path) -> pd.DataFrame:
    df = pd.read_excel(path, engine="openpyxl", sheet_name=0)
    return _clean_df(df)


def _parse_csv(path: Path) -> pd.DataFrame:
    # Пробуем разные кодировки для кириллицы
    for encoding in ("utf-8", "cp1251", "utf-8-sig"):
        try:
            df = pd.read_csv(path, encoding=encoding)
            return _clean_df(df)
        except (UnicodeDecodeError, Exception):
            continue
    df = pd.read_csv(path, encoding="utf-8", on_bad_lines="skip")
    return _clean_df(df)


def _parse_pdf(path: Path) -> pd.DataFrame:
    import pdfplumber

    # Собираем все таблицы по страницам; берём первую непустую с несколькими строками
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            tables = page.extract_tables()
            if not tables:
                continue
            for table in tables:
                if not table or len(table) < 2:
                    continue
                # Первая строка — заголовки, остальные — данные
                header = [str(c).strip() if c is not None else "" for c in table[0]]
                rows = [r for r in table[1:] if any(c is not None and str(c).strip() for c in r)]
                if not any(header) and not rows:
                    continue
                if len(header) != len(table[0]):
                    header = [str(c).strip() if c is not None else f"Col{i}" for i, c in enumerate(table[0])]
                # Выравниваем длину строк под число колонок
                n_cols = len(header)
                data = []
                for row in rows:
                    r = list(row) if hasattr(row, "__iter__") and not isinstance(row, str) else [row]
                    r = [None if c is None or (isinstance(c, str) and not c.strip()) else c for c in r]
                    data.append((r + [None] * n_cols)[:n_cols])
                df = pd.DataFrame(data, columns=header)
                return _clean_df(df)
        # Таблиц не найдено — пробуем извлечь текст построчно
        for page in pdf.pages:
            text = page.extract_text()
            if not (text and text.strip()):
                continue
            lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
            if lines:
                df = pd.DataFrame({"Текст": lines})
                return _clean_df(df)
    return pd.DataFrame()


def _clean_df(df: pd.DataFrame) -> pd.DataFrame:
    df = df.dropna(how="all").reset_index(drop=True)
    df.columns = [str(c).strip() for c in df.columns]
    return df
