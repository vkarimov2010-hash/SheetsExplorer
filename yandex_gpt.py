"""
Модуль для работы с YandexGPT API.
"""

import os
import requests
from typing import List, Dict, Optional
from dotenv import load_dotenv

load_dotenv()

# URL для YandexGPT API
YANDEX_GPT_URL = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"


def get_yandex_gpt_response(messages: List[Dict[str, str]], api_key: Optional[str] = None) -> Optional[str]:
    """
    Отправляет запрос к YandexGPT API и получает ответ.
    
    Args:
        messages: Список сообщений в формате [{"role": "user", "text": "..."}, ...]
        api_key: API ключ YandexGPT. Если не указан, берется из переменной окружения.
    
    Returns:
        Текст ответа от модели или None в случае ошибки.
    """
    if api_key is None:
        api_key = os.getenv('YANDEX_GPT_KEY')
    
    if not api_key:
        print("Ошибка: Не найден API ключ YandexGPT. Убедитесь, что YANDEX_GPT_KEY указан в файле .env")
        return None
    
    folder_id = os.getenv('YANDEX_FOLDER_ID', '')
    if not folder_id:
        print("Ошибка: Не найден ID каталога Yandex Cloud. Убедитесь, что YANDEX_FOLDER_ID указан в файле .env")
        return None
    
    headers = {
        'Authorization': f'Api-Key {api_key}',
        'Content-Type': 'application/json'
    }
    
    payload = {
        'modelUri': f'gpt://{folder_id}/yandexgpt/latest',
        'completionOptions': {
            'stream': False,
            'temperature': 0.6,
            'maxTokens': 2000
        },
        'messages': messages
    }
    
    try:
        response = requests.post(
            YANDEX_GPT_URL,
            headers=headers,
            json=payload,
            timeout=30
        )
        
        response.raise_for_status()
        result = response.json()
        
        # Извлекаем ответ из структуры YandexGPT
        if 'result' in result and 'alternatives' in result['result']:
            if len(result['result']['alternatives']) > 0:
                return result['result']['alternatives'][0]['message']['text']
        
        return None
        
    except requests.exceptions.RequestException as e:
        print(f"Ошибка при запросе к YandexGPT: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Ответ сервера: {e.response.text}")
        return None
    except Exception as e:
        print(f"Неожиданная ошибка при работе с YandexGPT: {e}")
        return None
