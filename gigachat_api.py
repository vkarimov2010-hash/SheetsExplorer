"""
Модуль для работы с GigaChat API.
"""

import requests
from typing import List, Dict, Optional
from get_token import get_gigachat_token, clear_token_cache

# URL для GigaChat API
GIGACHAT_API_URL = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"


def get_gigachat_response(messages: List[Dict[str, str]], token: Optional[str] = None) -> Optional[str]:
    """
    Отправляет запрос к GigaChat API и получает ответ.
    
    Args:
        messages: Список сообщений в формате [{"role": "user", "content": "..."}, ...]
        token: Токен доступа GigaChat. Если не указан, получается автоматически.
    
    Returns:
        Текст ответа от модели или None в случае ошибки.
    """
    if token is None:
        token = get_gigachat_token()
    
    if not token:
        return None
    
    headers = {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }
    
    payload = {
        'model': 'GigaChat',
        'messages': messages,
        'temperature': 0.6,
        'max_tokens': 2000
    }
    
    # Отключаем предупреждения о небезопасных запросах
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    
    max_retries = 2  # Максимум 2 попытки (вторая с обновленным токеном)
    
    for attempt in range(max_retries):
        try:
            # verify=False необходим из-за самоподписанного сертификата GigaChat API
            response = requests.post(
                GIGACHAT_API_URL,
                headers=headers,
                json=payload,
                timeout=30,
                verify=False  # Отключаем проверку SSL для самоподписанного сертификата
            )
            
            # Проверяем статус ответа
            if response.status_code == 401:
                # Токен истек - обновляем и повторяем запрос
                if attempt < max_retries - 1:
                    print("Токен истек (401). Обновление токена...")
                    clear_token_cache()
                    token = get_gigachat_token(force_refresh=True)
                    if token:
                        headers['Authorization'] = f'Bearer {token}'
                        continue
                    else:
                        print("Не удалось обновить токен")
                        return None
                else:
                    print("Не удалось получить ответ после обновления токена")
                    return None
            
            response.raise_for_status()
            result = response.json()
            
            # Извлекаем ответ из структуры GigaChat
            if 'choices' in result and len(result['choices']) > 0:
                return result['choices'][0]['message']['content']
            
            return None
            
        except requests.exceptions.HTTPError as e:
            if e.response and e.response.status_code == 401:
                # Токен истек - обновляем и повторяем запрос
                if attempt < max_retries - 1:
                    print("Токен истек (401). Обновление токена...")
                    clear_token_cache()
                    token = get_gigachat_token(force_refresh=True)
                    if token:
                        headers['Authorization'] = f'Bearer {token}'
                        continue
                    else:
                        print("Не удалось обновить токен")
                        return None
                else:
                    print("Не удалось получить ответ после обновления токена")
                    return None
            else:
                print(f"Ошибка HTTP при запросе к GigaChat: {e}")
                if hasattr(e, 'response') and e.response is not None:
                    print(f"Ответ сервера: {e.response.text}")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"Ошибка при запросе к GigaChat: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"Ответ сервера: {e.response.text}")
            return None
        except Exception as e:
            print(f"Неожиданная ошибка при работе с GigaChat: {e}")
            return None
    
    return None
