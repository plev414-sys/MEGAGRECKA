
import urllib.request
import re
import time
from html.parser import HTMLParser
from urllib.parse import urljoin

PAGE_URL = "https://raspisanie.nikasoft.ru/43205143.html"


class Parser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.scripts = []

    def handle_starttag(self, tag, attrs):
        if tag == "script":
            src = dict(attrs).get("src")
            if src and "/static/public/" in src:
                self.scripts.append(src)


def download(url):
    for attempt in range(5):
        try:
            request = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0"}
            )
            with urllib.request.urlopen(request, timeout=40) as response:
                return response.read().decode("utf-8", errors="replace")
        except Exception as error:
            print("Ошибка:", error)
            if attempt < 4:
                time.sleep(10)
    raise RuntimeError("Не удалось скачать данные")


print("Получаем страницу...")
html = download(PAGE_URL)

parser = Parser()
parser.feed(html)

if not parser.scripts:
    raise RuntimeError("Файл школы не найден")

data_url = urljoin(PAGE_URL, parser.scripts[0])

print("Файл:", data_url)
print("Скачиваем расписание...")
data = download(data_url)

print("Размер файла:", len(data))

with open("output_nika_data.js", "w", encoding="utf-8") as f:
    f.write(data)

matches = list(re.finditer(r'["\']036["\']\s*:', data))

print("Записей с ID 036:", len(matches))

with open("output_diagnostic.txt", "w", encoding="utf-8") as f:
    f.write("КЛАСС 9А — ID 036\n")
    f.write("Файл: " + data_url + "\n")
    f.write("Всего записей: " + str(len(matches)) + "\n\n")

    for number, match in enumerate(matches[:20], 1):
        start = max(0, match.start() - 700)
        end = min(len(data), match.end() + 1200)

        f.write(f"\n===== ЗАПИСЬ {number} =====\n")
        f.write(data[start:end])
        f.write("\n")

print("Диагностика сохранена.")
