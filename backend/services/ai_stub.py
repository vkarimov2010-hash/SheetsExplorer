"""
Заглушка анализа данных нейросетью.
Позже можно подключить gigachat_api.get_gigachat_response или yandex_gpt.get_yandex_gpt_response.
"""
import pandas as pd
from typing import Optional

# Для будущего подключения:
# from gigachat_api import get_gigachat_response
# from yandex_gpt import get_yandex_gpt_response


def analyze_with_ai(df: Optional[pd.DataFrame], query: str) -> str:
    """
    Анализ данных с помощью нейросети (пока заглушка).
    В следующей версии: передать сводку по таблице и query в GigaChat или YandexGPT.
    """
    # Заглушка:
    # if df is not None and not df.empty:
    #     summary = f"Таблица: {len(df)} строк, колонки: {list(df.columns)}"
    #     messages = [
    #         {"role": "user", "content": f"Данные: {summary}. Вопрос пользователя: {query}"}
    #     ]
    #     return get_gigachat_response(messages) or get_yandex_gpt_response(messages) or "Ошибка API"
    return (
        "Анализ с помощью нейросети будет доступен в следующей версии. "
        "Здесь можно подключить GigaChat или YandexGPT."
    )
