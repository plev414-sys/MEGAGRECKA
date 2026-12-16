
import urllib.request
import re
import json
import os
from datetime import date
from html.parser import HTMLParser
from urllib.parse import urljoin


PAGE_URL = "https://raspisanie.nikasoft.ru/43205143.html"
CLASS_ID = "036"


class ScriptParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.scripts = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() == "script":
            src = dict(attrs).get("src")
            if src and "/static/public/" in src:
                self.scripts.append(src)


def download(url):
    request = urllib.request.Request(
        url, headers={"User-Agent": "Mozilla/5.0"}
    )
    with urllib.request.urlopen(request, timeout=40) as response:
        return response.read().decode("utf-8", errors="replace")


def extract_object(data, name):
    match = re.search(
        r'["\']' + re.escape(name) + r'["\']\s*:',
        data
    )
    if not match:
        raise ValueError("Не найден раздел: " + name)

    start = data.find("{", match.end())
    depth = 0
    in_string = False
    quote = None
    escaped = False

    for i in range(start, len(data)):
        ch = data[i]

        if in_string:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == quote:
                in_string = False
            continue

        if ch in ('"', "'"):
            in_string = True
            quote = ch
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return json.loads(data[start:i + 1])

    raise ValueError("Ошибка чтения раздела: " + name)


print("Скачиваем страницу...")
html = download(PAGE_URL)

parser = ScriptParser()
parser.feed(html)

if not parser.scripts:
    raise RuntimeError("Ссылка на файл Nika-Soft не найдена")

data_url = urljoin(PAGE_URL, parser.scripts[0])

print("Файл:", data_url)
print("Скачиваем данные...")
data = download(data_url)
print("Размер:", len(data))

subjects = extract_object(data, "SUBJECTS")
rooms = extract_object(data, "ROOMS")
teachers = extract_object(data, "TEACHERS")
times = extract_object(data, "LESSON_TIMES")
periods = extract_object(data, "PERIODS")
all_schedule = extract_object(data, "CLASS_SCHEDULE")

today = date.today()
period_id = None

for pid, period in periods.items():
    start = date.fromisoformat(
        period["b"][6:10] + "-" +
        period["b"][3:5] + "-" +
        period["b"][0:2]
    )
    end = date.fromisoformat(
        period["e"][6:10] + "-" +
        period["e"][3:5] + "-" +
        period["e"][0:2]
    )
    if start <= today <= end:
        period_id = pid
        break

if period_id is None:
    period_id = list(all_schedule.keys())[-1]

class_data = all_schedule[period_id][CLASS_ID]

days = {
    "1": "Понедельник",
    "2": "Вторник",
    "3": "Среда",
    "4": "Четверг",
    "5": "Пятница",
    "6": "Суббота",
    "7": "Воскресенье"
}

result = {}

for slot, lesson in class_data.items():
    if not slot.isdigit():
        continue

    day = slot[0]
    number = slot[1:]

    if day not in days:
        continue

    subject_ids = lesson.get("s", [])
    room_ids = lesson.get("r", [])
    teacher_ids = lesson.get("t", [])

    if isinstance(subject_ids, str):
        subject_ids = [subject_ids]
    if isinstance(room_ids, str):
        room_ids = [room_ids]
    if isinstance(teacher_ids, str):
        teacher_ids = [teacher_ids]

    result.setdefault(days[day], []).append({
        "number": int(number),
        "time": times.get(number, ["", ""]),
        "subjects": [subjects.get(x, x) for x in subject_ids],
        "rooms": [rooms.get(x, x) for x in room_ids],
        "teachers": [teachers.get(x, x) for x in teacher_ids],
        "groups": lesson.get("g", []),
        "cancelled": subject_ids == ["F"]
    })

for day in result:
    result[day].sort(key=lambda x: x["number"])

output = {
    "class": "9А",
    "school": "МАОУ СОШ № 40",
    "city": "Новороссийск",
    "updated": today.isoformat(),
    "period": periods[period_id],
    "schedule": result
}

os.makedirs("output", exist_ok=True)

with open("output/schedule.json", "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print("Расписание создано!")
print("Дней:", len(result))
print("Уроков:", sum(len(x) for x in result.values()))
