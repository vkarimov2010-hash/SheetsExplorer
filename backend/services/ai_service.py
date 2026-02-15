"""
Анализ данных нейросетями: GigaChat и YandexGPT.
Использует модули из корня проекта (gigachat_api, yandex_gpt, get_token).
В LLM передаются только видимые на экране данные и предварительный анализ.
"""
import os
import sys
from typing import Optional, Tuple

# Корень проекта SheetsExplorer (родитель каталога backend)
_BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PROJECT_ROOT = os.path.dirname(_BACKEND_DIR)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

# Загружаем .env из корня проекта
from dotenv import load_dotenv
load_dotenv(os.path.join(_PROJECT_ROOT, ".env"))

# Импорт после добавления пути
try:
    from get_token import get_gigachat_token
    _GIGACHAT_AVAILABLE = True
except Exception:
    _GIGACHAT_AVAILABLE = False
    get_gigachat_token = None

try:
    from gigachat_api import get_gigachat_response
except Exception:
    get_gigachat_response = None

try:
    from yandex_gpt import get_yandex_gpt_response
    _YANDEX_AVAILABLE = bool(os.getenv("YANDEX_GPT_KEY") and os.getenv("YANDEX_FOLDER_ID"))
except Exception:
    get_yandex_gpt_response = None
    _YANDEX_AVAILABLE = False


def get_connection_status() -> dict:
    """Проверка подключения GigaChat и YandexGPT."""
    gigachat = False
    if _GIGACHAT_AVAILABLE and get_gigachat_token:
        try:
            gigachat = bool(get_gigachat_token())
        except Exception:
            pass
    yandexgpt = _YANDEX_AVAILABLE
    return {"gigachat": gigachat, "yandexgpt": yandexgpt}


def _format_analysis_for_llm(analysis: dict) -> str:
    """Преобразует результат анализа в текст для LLM."""
    if not analysis or analysis.get("error"):
        return "(нет данных)"
    lines = []
    if analysis.get("dtypes"):
        lines.append("Типы колонок и пропуски:")
        for col, info in analysis["dtypes"].items():
            lines.append(f"  {col}: тип {info.get('dtype')}, заполнено {info.get('count')}, пропусков {info.get('missing')}")
    if analysis.get("describe"):
        lines.append("Статистика по числовым колонкам:")
        for col, stats in analysis["describe"].items():
            lines.append(f"  {col}: count={stats.get('count')}, mean={stats.get('mean')}, min={stats.get('min')}, max={stats.get('max')}")
    if analysis.get("pivot") and analysis["pivot"].get("rows"):
        p = analysis["pivot"]
        lines.append(f"Сводка: {p.get('group_column')} по {p.get('agg_column')}.")
    return "\n".join(lines) if lines else "(нет данных)"


def _build_user_message(
    query: str,
    table_columns: list,
    table_rows: list,
    total_rows: int,
    analysis_text: str,
) -> str:
    """Формирует текст для LLM: предупреждение о частичных данных, видимая таблица, анализ, вопрос."""
    parts = [
        "Ты анализируешь данные таблицы. Важно: ниже приведены только те строки, которые сейчас видны на экране пользователя (постраничный вывод). Это не полная таблица — всего в таблице строк: " + str(total_rows) + ".",
        "",
        "Предварительный анализ данных (статистика, типы колонок, сводки):",
        analysis_text or "(нет)",
        "",
        "Видимая часть таблицы (колонки и строки на текущей странице):",
    ]
    if table_columns:
        parts.append("Колонки: " + ", ".join(str(c) for c in table_columns))
        for i, row in enumerate(table_rows or []):
            parts.append("Строка " + str(i + 1) + ": " + ", ".join(str(c) for c in row))
    else:
        parts.append("(нет данных)")
    parts.extend(["", "Вопрос пользователя:", query])
    return "\n".join(parts)


def analyze_with_ai(
    query: str,
    table_columns: list,
    table_rows: list,
    total_rows: int,
    analysis: Optional[dict] = None,
    analysis_text: Optional[str] = None,
    provider: str = "gigachat",
) -> Tuple[Optional[str], str]:
    """
    Отправляет в LLM видимую часть таблицы и предварительный анализ.
    provider: "gigachat" или "yandexgpt" — в какую нейросеть отправить запрос.
    Возвращает (имя_нейросети_или_None, текст_ответа).
    """
    if not query or not query.strip():
        return None, "Введите вопрос по данным."
    text = analysis_text if analysis_text is not None else _format_analysis_for_llm(analysis or {})
    user_content = _build_user_message(
        query.strip(),
        table_columns or [],
        table_rows or [],
        total_rows or 0,
        text,
    )
    messages_giga = [{"role": "user", "content": user_content}]
    messages_yandex = [{"role": "user", "text": user_content}]
    provider = (provider or "gigachat").lower().strip()

    if provider == "yandexgpt":
        if get_yandex_gpt_response and _YANDEX_AVAILABLE:
            try:
                answer = get_yandex_gpt_response(messages_yandex)
                if answer and answer.strip():
                    return "YandexGPT", answer.strip()
            except Exception:
                pass
        return "YandexGPT", "Не удалось получить ответ от YandexGPT. Проверьте YANDEX_GPT_KEY и YANDEX_FOLDER_ID в .env."

    if provider == "gigachat":
        if get_gigachat_response:
            try:
                answer = get_gigachat_response(messages_giga)
                if answer and answer.strip():
                    return "GigaChat", answer.strip()
            except Exception:
                pass
        return "GigaChat", "Не удалось получить ответ от GigaChat. Проверьте AUTH_GIGA_KEY в .env и доступ к API."

    return None, "Укажите нейросеть: gigachat или yandexgpt."
