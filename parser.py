import requests
from datetime import datetime, timezone

API_BASE = "https://d1.vish-app.ru/api/v1"
GROUP_CODE = "ЭПИ-111"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "application/json",
}

def fetch_html():
    url = f"{API_BASE}/schedule?group={GROUP_CODE}"
    print(f"Запрашиваю расписание: {url}")
    
    resp = requests.get(url, headers=HEADERS, timeout=60)
    resp.raise_for_status()
    return resp.text

def parse_schedule(raw_data) -> dict:
    import json
    data = json.loads(raw_data)
    schedule = {}

    for lesson in data.get("list", []):
        date_str = lesson.get("date", "")[:10]
        if not date_str:
            continue
        try:
            lesson_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            continue

        subject_dict = lesson.get("subject", {})
        subject = subject_dict.get("ru", "") if isinstance(subject_dict, dict) else str(subject_dict)

        type_dict = lesson.get("lessonType", {})
        lesson_type = type_dict.get("label", {}).get("ru", "") if isinstance(type_dict, dict) else ""

        start_time = lesson.get("startAt", "")
        end_time = lesson.get("endAt", "")
        time_str = ""
        if start_time and end_time:
            time_str = f"{start_time[11:16]} — {end_time[11:16]}"

        lesson_info = {
            "number": lesson.get("number", 0),
            "time": time_str,
            "type": lesson_type,
            "subject": subject,
            "teacher": lesson.get("teacher", ""), 
            "room": lesson.get("room", ""),
            "groups": [GROUP_CODE], 
        }
        
        if not lesson_info["subject"] and not lesson_info["type"]:
            continue
            
        if lesson_date not in schedule:
            schedule[lesson_date] = []
        schedule[lesson_date].append(lesson_info)

    return schedule

if __name__ == "__main__":
    print(f"Проверяем расписание для группы: {GROUP_CODE}\n")
    try:
        raw = fetch_html()
        schedule = parse_schedule(raw)
        print(f"\nНайдено дней с парами: {len(schedule)}")
        for d in sorted(schedule.keys()):
            print(f"\n📅 {d.strftime('%d.%m.%Y')}:")
            for lesson in schedule[d]:
                print(f"  Пара {lesson['number']}: {lesson['subject']} | {lesson['type']} | {lesson['room']} | {lesson['time']}")
    except Exception as e:
        print(f"\n❌ ОШИБКА: {e}")
