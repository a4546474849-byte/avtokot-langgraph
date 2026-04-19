import requests
from bs4 import BeautifulSoup
import sys
import re

def validate_url(url):
    """Проверяет корректность URL"""
    regex = re.compile(
        r'^https?://'  # http:// или https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # домен
        r'localhost|'  # localhost
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # IP
        r'(?::\d+)?'  # опциональный порт
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    return url is not None and regex.search(url) is not None

def extract_headers(url):
    """Извлекает заголовки h1-h6 с веб-страницы"""
    try:
        # Устанавливаем User-Agent для имитации браузера
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        # Выполняем GET-запрос с таймаутом и проверкой SSL
        response = requests.get(url, headers=headers, timeout=10, verify=True)
        
        # Проверяем статус ответа
        if response.status_code != 200:
            print(f"Ошибка: Статус код {response.status_code}")
            return []
            
    except requests.exceptions.MissingSchema:
        print("Ошибка: Неверный формат URL. Убедитесь, что он начинается с http:// или https://")
        return []
    except requests.exceptions.ConnectionError:
        print("Ошибка: Не удалось подключиться к серверу. Проверьте URL и соединение с интернетом.")
        return []
    except requests.exceptions.Timeout:
        print("Ошибка: Время ожидания превышено.")
        return []
    except requests.exceptions.RequestException as e:
        print(f"Ошибка при выполнении запроса: {e}")
        return []

    try:
        # Парсим HTML-контент
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Находим все заголовки h1-h6
        headers_found = []
        for i in range(1, 7):
            tags = soup.find_all(f'h{i}')
            for tag in tags:
                headers_found.append((i, tag.get_text().strip()))
                
        return headers_found
        
    except Exception as e:
        print(f"Ошибка при парсинге HTML: {e}")
        return []

def main():
    # Получаем URL из аргументов командной строки или через input
    if len(sys.argv) > 1:
        url = sys.argv[1]
    else:
        url = input("Введите URL сайта: ").strip()
    
    # Проверяем корректность URL
    if not validate_url(url):
        print("Ошибка: Некорректный URL. Убедитесь, что он начинается с http:// или https://")
        return
    
    print(f"Обработка URL: {url}")
    
    # Извлекаем заголовки
    headers = extract_headers(url)
    
    if not headers:
        print("Заголовки h1-h6 не найдены на странице.")
        return
    
    # Выводим найденные заголовки
    print("\nНайденные заголовки:")
    print("-" * 40)
    for level, text in headers:
        if text:  # Проверяем, что текст заголовка не пустой
            print(f"H{level}: {text}")

if __name__ == "__main__":
    main()