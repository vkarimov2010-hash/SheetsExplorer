"""
Модуль для получения токена доступа GigaChat API.
Предоставляет функцию get_gigachat_token() для использования в других модулях проекта.
"""

import os
import uuid
import time
import requests
from typing import Optional
from dotenv import load_dotenv

# Загружаем переменные окружения из .env файла
load_dotenv()

# URL для получения токена
GIGACHAT_TOKEN_URL = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"

# Кэш для хранения токена и времени его получения
_token_cache: Optional[dict] = None


def get_gigachat_token(force_refresh: bool = False) -> Optional[str]:
    """
    Получает токен доступа GigaChat API.
    
    Args:
        force_refresh: Если True, принудительно обновляет токен, игнорируя кэш.
    
    Returns:
        Токен доступа в виде строки или None в случае ошибки.
    
    Raises:
        ValueError: Если не найдены необходимые переменные окружения.
    """
    global _token_cache
    
    # Проверяем наличие необходимых переменных окружения
    auth_key = os.getenv('AUTH_GIGA_KEY')
    if not auth_key:
        raise ValueError(
            "Не найдена переменная окружения AUTH_GIGA_KEY. "
            "Убедитесь, что она указана в файле .env"
        )
    
    # Проверяем, есть ли валидный токен в кэше
    if not force_refresh and _token_cache and _token_cache.get('token'):
        # Проверяем, не истек ли токен
        token_timestamp = _token_cache.get('timestamp', 0)
        expires_in = _token_cache.get('expires_in', 1800)
        current_time = time.time()
        elapsed_time = current_time - token_timestamp
        
        # Обновляем токен за 2 минуты до истечения (запас времени)
        safety_margin = 120  # 2 минуты в секундах
        if elapsed_time < (expires_in - safety_margin):
            # Токен еще валиден
            return _token_cache['token']
        else:
            # Токен истек или скоро истечет - очищаем кэш для обновления
            print(f"Токен истек (прошло {elapsed_time:.0f} сек из {expires_in} сек). Обновление...")
            _token_cache = None
    
    # Генерируем уникальный RqUID для каждого запроса
    rq_uid = str(uuid.uuid4())
    
    # Подготавливаем данные запроса
    payload = {
        'scope': 'GIGACHAT_API_PERS'
    }
    
    headers = {
        'Content-Type': 'application/x-www-form-urlencoded',
        'Accept': 'application/json',
        'RqUID': rq_uid,
        'Authorization': f'Basic {auth_key}'
    }
    
    # Настройки для повторных попыток
    max_retries = 3
    retry_delay = 2  # секунды
    
    # Отключаем предупреждения о небезопасных запросах
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    
    for attempt in range(max_retries):
        try:
            # Выполняем запрос на получение токена
            # verify=False необходим из-за самоподписанного сертификата GigaChat API
            response = requests.post(
                GIGACHAT_TOKEN_URL,
                headers=headers,
                data=payload,
                timeout=30,  # Увеличен таймаут до 30 секунд
                verify=False,  # Отключаем проверку SSL для самоподписанного сертификата
                stream=False  # Отключаем потоковую передачу для стабильности
            )
            
            # Проверяем статус ответа
            response.raise_for_status()
            
            # Парсим JSON ответ
            token_data = response.json()
            
            # Извлекаем токен из ответа
            access_token = token_data.get('access_token')
            
            if not access_token:
                print(f"Ошибка: токен не найден в ответе. Ответ: {token_data}")
                return None
            
            # Сохраняем токен в кэш с временной меткой
            expires_in = token_data.get('expires_in', 1800)  # По умолчанию 30 минут (1800 секунд)
            _token_cache = {
                'token': access_token,
                'expires_in': expires_in,
                'timestamp': time.time()  # Сохраняем время получения токена
            }
            
            print(f"Токен получен успешно. Действителен {expires_in} секунд ({expires_in // 60} минут)")
            
            return access_token
            
        except (requests.exceptions.ConnectionError, 
                requests.exceptions.Timeout,
                ConnectionResetError,
                requests.exceptions.RequestException) as e:
            # Ошибки соединения - повторяем попытку
            if attempt < max_retries - 1:
                wait_time = retry_delay * (attempt + 1)  # Экспоненциальная задержка
                print(f"Ошибка соединения при попытке {attempt + 1}/{max_retries}: {e}")
                print(f"Повторная попытка через {wait_time} секунд...")
                time.sleep(wait_time)
                # Генерируем новый RqUID для новой попытки
                rq_uid = str(uuid.uuid4())
                headers['RqUID'] = rq_uid
                continue
            else:
                print(f"Не удалось получить токен после {max_retries} попыток: {e}")
                return None
                
        except ValueError as e:
            print(f"Ошибка парсинга JSON ответа: {e}")
            return None
        except Exception as e:
            print(f"Неожиданная ошибка при получении токена: {e}")
            return None
    
    return None


def clear_token_cache() -> None:
    """Очищает кэш токена, принуждая следующий вызов получить новый токен."""
    global _token_cache
    _token_cache = None


if __name__ == "__main__":
    # Пример использования при запуске модуля напрямую
    token = get_gigachat_token()
    if token:
        print(f"Токен успешно получен: {token[:20]}...")
    else:
        print("Не удалось получить токен")