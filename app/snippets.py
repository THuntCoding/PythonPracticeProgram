"""Saves the learner's passing solutions into a personal snippet library."""

from datetime import datetime
from pathlib import Path

SNIPPETS_DIR = Path(__file__).resolve().parent.parent / "my_code"


def save_snippet(lesson_id: str, title: str, code: str) -> Path:
    SNIPPETS_DIR.mkdir(exist_ok=True)
    path = SNIPPETS_DIR / f"{lesson_id}.py"
    header = f'"""{title}\nSaved: {datetime.now().strftime("%Y-%m-%d %H:%M")}\n"""\n\n'
    path.write_text(header + code.strip() + "\n", encoding="utf-8")
    return path
