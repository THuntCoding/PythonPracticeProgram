"""Decides whether a lesson's check passes, given a run result."""

import json
from pathlib import Path

from app.sandbox import LESSON_DIR


def check_lesson(lesson: dict, run_result, lessons_path: Path) -> tuple[bool, str]:
    check = lesson["check"]
    check_type = check["type"]

    if check_type == "meta_lesson_count":
        current = json.loads(lessons_path.read_text(encoding="utf-8"))
        if len(current) >= check["min_count"]:
            return True, f"Found {len(current)} lessons in lessons.json. Nice work!"
        return False, f"lessons.json still has only {len(current)} lessons. Add one more and save the file."

    if not run_result.ok:
        return False, f"Your code raised an error:\n{run_result.error}"

    if check_type == "stdout_contains":
        if check["value"] in run_result.stdout:
            return True, "Output matched. Well done!"
        return False, f"Expected your output to contain:\n{check['value']}\n\nYour output was:\n{run_result.stdout or '(nothing printed)'}"

    if check_type == "stdout_equals":
        if run_result.stdout.strip() == check["value"].strip():
            return True, "Output matched exactly. Well done!"
        return False, f"Expected exactly:\n{check['value']}\n\nGot:\n{run_result.stdout}"

    if check_type == "var_equals":
        actual = run_result.namespace.get(check["var"])
        if actual == check["value"]:
            return True, f"{check['var']} = {actual!r}. Correct!"
        return False, f"Expected {check['var']} to equal {check['value']!r}, got {actual!r}."

    if check_type == "var_len_equals":
        actual = run_result.namespace.get(check["var"])
        if actual is not None and len(actual) == check["value"]:
            return True, f"len({check['var']}) == {check['value']}. Correct!"
        got = len(actual) if actual is not None else "undefined"
        return False, f"Expected len({check['var']}) to equal {check['value']}, got {got}."

    if check_type == "file_contains":
        file_path = LESSON_DIR / check["path"]
        if not file_path.exists():
            return False, f"Expected a file at {file_path.name} but it doesn't exist yet."
        content = file_path.read_text(encoding="utf-8")
        if check["value"] in content:
            return True, f"{file_path.name} contains what we expected. Correct!"
        return False, f"{file_path.name} exists, but doesn't contain:\n{check['value']}\n\nIt contains:\n{content}"

    if check_type == "dict_has_keys":
        actual = run_result.namespace.get(check["var"])
        if not isinstance(actual, dict):
            return False, f"Expected {check['var']} to be a dictionary."
        missing = [k for k in check["keys"] if not actual.get(k)]
        if missing:
            return False, f"{check['var']} is missing a value for: {', '.join(missing)}"
        return True, f"{check['var']} has all the fields we expected. Correct!"

    return False, f"Unknown check type: {check_type}"
