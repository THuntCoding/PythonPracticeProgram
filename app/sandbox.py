"""A scratch folder lessons can write real files into, without touching
anything else in the project. Contents are throwaway (gitignored)."""

from pathlib import Path

LESSON_DIR = Path(__file__).resolve().parent.parent / "data" / "lesson_files"


def ensure_lesson_dir() -> Path:
    LESSON_DIR.mkdir(parents=True, exist_ok=True)
    return LESSON_DIR
