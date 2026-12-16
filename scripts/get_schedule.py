import urllib.request
from html.parser import HTMLParser
from urllib.parse import urljoin
import re

URL = "https://raspisanie.nikasoft.ru/43205143.html"


class Parser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.scripts = []

    def handle_starttag(self, tag, attrs):
        if tag == "script":
            src = dict(attrs).get("src")
            if src and "/static/public/" in src:
                self.scripts.append(src)


def get(url):
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8", errors="replace")


html = get(URL)
parser = Parser()
parser.feed(html)

if not parser.scripts:
    print("Файл с данными школы не найден")
    raise SystemExit(1)

data_url = urljoin(URL, parser.scripts[0])
data = get(data_url)

print("ФАЙЛ:", data_url)
print("РАЗМЕР:", len(data), "символов")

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

for pattern in patterns:
    matches = list(re.finditer(pattern, data, re.IGNORECASE))
    for match in matches[:3]:
        start = max(0, match.start() - 250)
        end = min(len(data), match.end() + 500)
        print("\n--- НАЙДЕНО:", pattern, "---")
        print(data[start:end])
        found += 1

if found == 0:
    print("\nНАЧАЛО ФАЙЛА:")
    print(data[:5000])
