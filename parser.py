import requests
from datetime import date, datetime
from typing import Optional

API_URL = "https://api.vish-app.ru/api/v1"

GROUP_CODE = "ЭПИ-111"  

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "application/json",
}

def fetch_html():
    url = f"{API_URL}/schedule?group={GROUP_CODE}"
    resp = requests.get(url, headers=HEADERS, timeout=60)
    resp.raise_for_status()
    return resp.text  

def parse_schedule(raw_data) -> dict[date, list[dict]]:
    import json
    data = json.loads(raw_data)  

    schedule: dict[date, list[dict]] = {}

    for lesson in data.get("lessons", []):
        date_str = lesson.get("date", "")[:10]  
        if not date_str:
            continue
        try:
            lesson_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            continue

        lesson_info = {
            "number": lesson.get("lessonNumber", 0),  
            "time": lesson.get("time", ""),           
            "type": lesson.get("lessonType", ""),    
            "subject": lesson.get("subject", ""),   
            "teacher": lesson.get("teacher", ""),    
            "room": lesson.get("auditory", ""),      
            "groups": lesson.get("groups", []),      
        }

        if not lesson_info["subject"] and not lesson_info["type"]:
            continue

        if lesson_date not in schedule:
            schedule[lesson_date] = []
        schedule[lesson_date].append(lesson_info)

    return schedule
