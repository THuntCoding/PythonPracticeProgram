"""Loads and saves which lessons the learner has completed, plus a
day-by-day history used to compute a streak."""

import json
from datetime import date, timedelta
from pathlib import Path

PROGRESS_PATH = Path(__file__).resolve().parent.parent / "data" / "progress.json"


def _empty():
    return {"completed": [], "history": {}}


def load_progress_data() -> dict:
    if not PROGRESS_PATH.exists():
        return _empty()
    data = json.loads(PROGRESS_PATH.read_text(encoding="utf-8"))
    data.setdefault("completed", [])
    data.setdefault("history", {})
    return data


def load_progress() -> set:
    return set(load_progress_data()["completed"])


def record_completion(lesson_id: str) -> dict:
    data = load_progress_data()
    completed = set(data["completed"])
    completed.add(lesson_id)
    data["completed"] = sorted(completed)

    today_key = date.today().isoformat()
    today_list = data["history"].setdefault(today_key, [])
    if lesson_id not in today_list:
        today_list.append(lesson_id)

    PROGRESS_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return data


def save_progress(completed: set) -> None:
    data = load_progress_data()
    data["completed"] = sorted(completed)
    PROGRESS_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")


def compute_streak(history: dict) -> int:
    """Consecutive days with at least one completion, counting back from
    today. Today doesn't have to have activity yet for the streak to still
    be 'alive' -- it only breaks once a full day is skipped."""
    today = date.today()

    if history.get(today.isoformat()):
        day = today
    else:
        day = today - timedelta(days=1)
        if not history.get(day.isoformat()):
            return 0

    streak = 0
    while history.get(day.isoformat()):
        streak += 1
        day -= timedelta(days=1)
    return streak
