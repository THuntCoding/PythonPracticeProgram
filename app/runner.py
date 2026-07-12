"""Executes the learner's code and reports what happened.

Runs in-process (not sandboxed) on purpose: this is a local tool where the
user runs their own code, same trust model as IDLE or a Jupyter cell.
"""

import io
import contextlib

from app.sandbox import ensure_lesson_dir


class RunResult:
    def __init__(self, stdout, error, namespace):
        self.stdout = stdout
        self.error = error
        self.namespace = namespace

    @property
    def ok(self):
        return self.error is None


def _fake_input(prompt=""):
    """input() would block waiting on real stdin, which this GUI has none
    of -- that would freeze the whole app. Simulate typing 'Ada' instead."""
    print(prompt, end="")
    return "Ada"


def run_code(code: str, extra_globals: dict | None = None) -> RunResult:
    namespace = {"input": _fake_input, "LESSON_DIR": ensure_lesson_dir()}
    namespace.update(extra_globals or {})
    buffer = io.StringIO()
    try:
        with contextlib.redirect_stdout(buffer):
            exec(code, namespace)
        return RunResult(buffer.getvalue(), None, namespace)
    except Exception as exc:
        return RunResult(buffer.getvalue(), f"{type(exc).__name__}: {exc}", namespace)
