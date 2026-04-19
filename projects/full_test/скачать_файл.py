import requests
import os

def скачать_файл(url, путь_к_файлу):
    response = requests.get(url, stream=True)
    if response.status_code == 200:
        with open(путь_к_файлу, 'wb') as файл:
            for chunk in response.iter_content(1024):
                файл.write(chunk)
        print(f'Файл скачан: {путь_к_файлу}')
    else:
        print(f'Ошибка скачивания файла: {response.status_code}')