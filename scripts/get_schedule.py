
import urllib.request
import urllib.error
import time
import re
import os
from html.parser import HTMLParser
from urllib.parse import urljoin

PAGE_URL = "https://raspisanie.nikasoft.ru/43205143.html"


class ScriptParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.scripts = []

    def handle_starttag(self, tag, attrs):
        if tag == "script":
            src = dict(attrs).get("src")
            if src and "/static/public/" in src:
                self.scripts.append(src)


def download(url, attempts=5):
    for attempt in range(1, attempts + 1):
        try:
            print(f"Подключение {attempt}/{attempts}: {url}")
            request = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0"}
            )
            with urllib.request.urlopen(request, timeout=40) as response:
                return response.read().decode("utf-8", errors="replace")
        except Exception as error:
            print(f"Ошибка подключения: {error}")
            if attempt < attempts:
                time.sleep(10)

    raise RuntimeError("Не удалось подключиться после нескольких попыток")


def main():
    os.makedirs("output", exist_ok=True)

    print("ШАГ 1: Получаем страницу школы")
    html = download(PAGE_URL)

    parser = ScriptParser()
    parser.feed(html)

    if not parser.scripts:
        raise RuntimeError("На странице не найден файл данных школы")

    data_url = urljoin(PAGE_URL, parser.scripts[0])

    print("ШАГ 2: Найден файл данных")
    print(data_url)

    data = download(data_url)

    with open("output/nika_data.js", "w", encoding="utf-8") as file:
        file.write(data)

    print("ШАГ 3: Файл сохранён")
    print("Размер:", len(data), "символов")

    patterns = [
        r"9\s*[АA]",
        r"понедельник",
        r"вторник",
        r"среда",
        r"четверг",
        r"пятница",
        r"суббота",
        r"кабинет",
        r"расписание"
    ]

    found = 0

    with open("output/diagnostic.txt", "w", encoding="utf-8") as report:
        report.write("Файл: " + data_url + "\n")
        report.write("Размер: " + str(len(data)) + "\n")

        for pattern in patterns:
            matches = list(re.finditer(pattern, data, re.IGNORECASE))

            for match in matches[:5]:
                start = max(0, match.start() - 300)
                end = min(len(data), match.end() + 700)

                fragment = data[start:end]
                report.write(
                    "\n\n--- НАЙДЕНО: " + pattern + " ---\n"
                )
                report.write(fragment)
                found += 1

    print("ШАГ 4: Диагностика завершена")
    print("Найдено совпадений:", found)
    print("Файлы находятся в папке output")


if __name__ == "__main__":
    main()
