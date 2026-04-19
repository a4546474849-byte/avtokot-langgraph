import requests

def скачать_файл(url, файл):
    response = requests.get(url)
    with open(файл, 'wb') as f:
        f.write(response.content)

url = input("Введите URL файла: ")
файл = input("Введите имя файла: ")
скачать_файл(url, файл)