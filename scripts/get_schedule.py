import urllib.request
from html.parser import HTMLParser
from urllib.parse import urljoin

URL = "https://raspisanie.nikasoft.ru/43205143.html"


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.scripts = []
        self.frames = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)

        if tag == "script" and attrs.get("src"):
            self.scripts.append(attrs["src"])

        if tag == "iframe" and attrs.get("src"):
            self.frames.append(attrs["src"])

        if tag == "a" and attrs.get("href"):
            self.links.append(attrs["href"])


request = urllib.request.Request(
    URL,
    headers={"User-Agent": "Mozilla/5.0"}
)

with urllib.request.urlopen(request, timeout=30) as response:
    html = response.read().decode("utf-8", errors="replace")

parser = PageParser()
parser.feed(html)

print("СТАТУС: страница получена")
print("\nСКРИПТЫ:")
for item in parser.scripts:
    print(urljoin(URL, item))

print("\nФРЕЙМЫ:")
for item in parser.frames:
    print(urljoin(URL, item))

print("\nССЫЛКИ С РАСПИСАНИЕМ:")
for item in parser.links:
    if any(word in item.lower() for word in ("schedule", "class", "data", "nika")):
        print(urljoin(URL, item))
