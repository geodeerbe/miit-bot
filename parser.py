import requests
import json
from datetime import datetime
from bs4 import BeautifulSoup

GROUP_ID = "216019"
API_URL = f"https://miit.ru/api/timetable/{GROUP_ID}"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "application/json",
}

def fetch_html():
    print(f"Запрашиваю расписание с сайта: {API_URL}")
    resp = requests.get(API_URL, headers=HEADERS, timeout=60)
    resp.raise_for_status()
    return resp.text

def parse_schedule(raw_data) -> dict:
    data = json.loads(raw_data)
    schedule = {}

    for lesson in data:
        date_str = lesson.get("eventStartDateTime", "")[:10]
        if not date_str:
            continue
        try:
            lesson_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            continue

        subject = lesson.get("text", "").strip()
        lesson_type = lesson.get("textTitle", "").strip()

        start = lesson.get("slotStartDisplay", "")
        end = lesson.get("slotEndDisplay", "")
        time_str = f"{start} — {end}" if start and end else ""

        room = ""
        rooms_xml = lesson.get("roomsXml", "")
        if rooms_xml:
            soup = BeautifulSoup(rooms_xml, "html.parser")
            room_tag = soup.find("name")
            if room_tag:
                room = room_tag.text

        teacher = ""
        lecturers_xml = lesson.get("lecturersXml", "")
        if lecturers_xml:
            soup = BeautifulSoup(lecturers_xml, "html.parser")
            teacher_tag = soup.find("short_fio")
            if teacher_tag:
                teacher = teacher_tag.text

        groups = []
        groups_xml = lesson.get("edGroupsXml", "")
        if groups_xml:
            soup = BeautifulSoup(groups_xml, "html.parser")
            for g in soup.find_all("name"):
                groups.append(g.text)

        lesson_info = {
            "number": lesson.get("slotNumber", 0),
            "time": time_str,
            "type": lesson_type,
            "subject": subject,
            "teacher": teacher,
            "room": room,
            "groups": groups,
        }
        
        if not lesson_info["subject"] and not lesson_info["type"]:
            continue
            
        if lesson_date not in schedule:
            schedule[lesson_date] = []
        schedule[lesson_date].append(lesson_info)

    return schedule

if __name__ == "__main__":
    try:
        raw = fetch_html()
        schedule = parse_schedule(raw)
        print(f"\nНайдено дней с парами: {len(schedule)}")
        for d in sorted(schedule.keys()):
            print(f"\n📅 {d.strftime('%d.%m.%Y')}:")
            for lesson in schedule[d]:
                print(f"  Пара {lesson['number']}: {lesson['subject']} | {lesson['type']} | {lesson['room']} | {lesson['teacher']} | {lesson['time']}")
    except Exception as e:
        print(f"\n❌ ОШИБКА: {e}")
