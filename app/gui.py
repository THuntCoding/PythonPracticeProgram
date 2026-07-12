"""Python Practice Program main window: collapsible lesson groups, explanation, code editor, output console."""

import json
import tkinter as tk
from pathlib import Path
from tkinter import font as tkfont
from tkinter import messagebox, scrolledtext, ttk

from app.checker import check_lesson
from app.progress import compute_streak, load_progress, load_progress_data, record_completion
from app.runner import run_code
from app.snippets import save_snippet

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
LESSONS_PATH = DATA_DIR / "lessons.json"

# Canonical group order, basic -> intermediate, capstones and the meta/bonus
# lessons last. Any group in lessons.json not listed here is appended at the
# end automatically, so adding a brand-new group never silently hides it.
GROUP_ORDER = [
    "Fundamentals",
    "Control Flow",
    "Data Structures",
    "Functions & Code Organization",
    "Strings & Text Processing",
    "Files & Data",
    "Error Handling & Debugging",
    "Object-Oriented Programming",
    "Modules & Standard Library",
    "Intermediate Practical Skills",
    "Capstone Mini-Projects",
    "Bonus: Extend Python Practice Program",
]

GROUP_PREFIX = "group::"


def load_lessons():
    return json.loads(LESSONS_PATH.read_text(encoding="utf-8"))


def _ordered_groups(lessons):
    present = {lesson["group"] for lesson in lessons}
    ordered = [g for g in GROUP_ORDER if g in present]
    ordered += sorted(present - set(ordered))
    return ordered


class PythonPracticeProgramApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Python Practice Program — learn Python by building it")
        self.root.geometry("1050x700")

        self.lessons = load_lessons()
        self.completed = load_progress()
        self.current_lesson = None
        self.group_open = {}
        self._suppress_select_event = False

        mono = tkfont.Font(family="Consolas", size=11)

        # --- layout: sidebar | main ---
        container = ttk.Frame(root)
        container.pack(fill="both", expand=True)

        sidebar = ttk.Frame(container, width=300)
        sidebar.pack(side="left", fill="y", padx=(8, 4), pady=8)
        sidebar.pack_propagate(False)

        ttk.Label(sidebar, text="Lessons", font=("Segoe UI", 12, "bold")).pack(anchor="w")

        tree_frame = ttk.Frame(sidebar)
        tree_frame.pack(fill="both", expand=True, pady=(4, 4))

        self.lesson_tree = ttk.Treeview(tree_frame, show="tree", selectmode="browse")
        tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=self.lesson_tree.yview)
        self.lesson_tree.configure(yscrollcommand=tree_scroll.set)
        self.lesson_tree.pack(side="left", fill="both", expand=True)
        tree_scroll.pack(side="right", fill="y")

        self.lesson_tree.bind("<<TreeviewSelect>>", self._on_select_lesson)
        self.lesson_tree.bind("<<TreeviewOpen>>", self._on_group_toggle)
        self.lesson_tree.bind("<<TreeviewClose>>", self._on_group_toggle)

        self.progress_label = ttk.Label(sidebar, text="")
        self.progress_label.pack(anchor="w")

        self.streak_label = ttk.Label(sidebar, text="")
        self.streak_label.pack(anchor="w")

        ttk.Button(sidebar, text="View My Stats", command=self.on_show_stats).pack(fill="x", pady=(6, 0))

        main = ttk.Frame(container)
        main.pack(side="left", fill="both", expand=True, padx=(4, 8), pady=8)

        self.title_label = ttk.Label(main, text="", font=("Segoe UI", 14, "bold"))
        self.title_label.pack(anchor="w")

        self.explanation_text = scrolledtext.ScrolledText(main, height=8, wrap="word", font=("Segoe UI", 10))
        self.explanation_text.pack(fill="x", pady=(6, 6))
        self.explanation_text.configure(state="disabled")

        self.task_label = ttk.Label(main, text="", font=("Segoe UI", 10, "italic"), wraplength=680, justify="left")
        self.task_label.pack(anchor="w", pady=(0, 6))

        ttk.Label(main, text="Your code:", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.code_editor = scrolledtext.ScrolledText(main, height=12, font=mono, undo=True)
        self.code_editor.pack(fill="both", expand=True, pady=(2, 6))

        button_row = ttk.Frame(main)
        button_row.pack(fill="x", pady=(0, 6))
        ttk.Button(button_row, text="Run Code", command=self.on_run).pack(side="left")
        ttk.Button(button_row, text="Check My Work", command=self.on_check).pack(side="left", padx=(6, 0))
        ttk.Button(button_row, text="Show Hint", command=self.on_show_hint).pack(side="left", padx=(6, 0))
        ttk.Button(button_row, text="Reset Starter Code", command=self.on_reset).pack(side="left", padx=(6, 0))

        ttk.Label(main, text="Output:", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.output_text = scrolledtext.ScrolledText(main, height=8, font=mono, foreground="#1a5d1a")
        self.output_text.pack(fill="both", expand=True)
        self.output_text.configure(state="disabled")

        first_lesson_id = self.lessons[0]["id"] if self.lessons else None
        self._refresh_lesson_list(select_id=first_lesson_id)
        if first_lesson_id:
            self._load_lesson_by_id(first_lesson_id)

    # --- lesson tree ---

    def _on_group_toggle(self, _event):
        item = self.lesson_tree.focus()
        if item.startswith(GROUP_PREFIX):
            group = item[len(GROUP_PREFIX):]
            self.group_open[group] = self.lesson_tree.item(item, "open")

    def _refresh_lesson_list(self, select_id=None):
        self.lesson_tree.delete(*self.lesson_tree.get_children())

        groups = _ordered_groups(self.lessons)
        for group in groups:
            group_lessons = [l for l in self.lessons if l["group"] == group]
            done_in_group = sum(1 for l in group_lessons if l["id"] in self.completed)
            is_open = self.group_open.get(group, done_in_group < len(group_lessons))
            group_iid = f"{GROUP_PREFIX}{group}"
            self.lesson_tree.insert(
                "", "end", iid=group_iid,
                text=f"{group}  ({done_in_group}/{len(group_lessons)})",
                open=is_open,
            )
            for lesson in group_lessons:
                mark = "✓ " if lesson["id"] in self.completed else "    "
                self.lesson_tree.insert(
                    group_iid, "end", iid=lesson["id"],
                    text=f"{mark}{lesson['title']}",
                )

        if select_id:
            self._suppress_select_event = True
            try:
                self.lesson_tree.selection_set(select_id)
                self.lesson_tree.see(select_id)
            except tk.TclError:
                pass
            self._suppress_select_event = False

        done = len(self.completed)
        total = len(self.lessons)
        self.progress_label.configure(text=f"{done}/{total} complete")

        streak = compute_streak(load_progress_data()["history"])
        streak_text = f"Streak: {streak} day{'s' if streak != 1 else ''}" if streak > 0 else "No streak yet — complete a lesson today!"
        self.streak_label.configure(text=streak_text)

    def _on_select_lesson(self, _event):
        if self._suppress_select_event:
            return
        selection = self.lesson_tree.selection()
        if not selection:
            return
        item = selection[0]
        if item.startswith(GROUP_PREFIX):
            return
        self._load_lesson_by_id(item)

    def _load_lesson_by_id(self, lesson_id):
        lesson = next((l for l in self.lessons if l["id"] == lesson_id), None)
        if lesson is None:
            return
        self.current_lesson = lesson
        self.title_label.configure(text=f"{lesson['group']} — {lesson['title']}")

        self.explanation_text.configure(state="normal")
        self.explanation_text.delete("1.0", "end")
        self.explanation_text.insert("1.0", lesson["explanation"])
        self.explanation_text.configure(state="disabled")

        self.task_label.configure(text="Task: " + lesson["task"])

        self.code_editor.delete("1.0", "end")
        self.code_editor.insert("1.0", lesson["starter_code"])

        self._set_output("")

    # --- actions ---

    def _set_output(self, text):
        self.output_text.configure(state="normal")
        self.output_text.delete("1.0", "end")
        self.output_text.insert("1.0", text)
        self.output_text.configure(state="disabled")

    def on_run(self):
        code = self.code_editor.get("1.0", "end")
        result = run_code(code)
        if result.ok:
            self._set_output(result.stdout or "(no output)")
        else:
            self._set_output(f"Error:\n{result.error}")

    def on_check(self):
        if self.current_lesson is None:
            return
        # reload lessons.json fresh so the meta lesson can detect edits
        self.lessons = load_lessons()
        lesson = next(l for l in self.lessons if l["id"] == self.current_lesson["id"])
        self.current_lesson = lesson

        code = self.code_editor.get("1.0", "end")
        result = run_code(code)
        passed, message = check_lesson(lesson, result, LESSONS_PATH)

        self._set_output((result.stdout or "") + ("\n\n" if result.stdout else "") + message)

        if passed:
            record_completion(lesson["id"])
            self.completed.add(lesson["id"])
            saved_path = save_snippet(lesson["id"], lesson["title"], code)
            self._refresh_lesson_list(select_id=lesson["id"])
            messagebox.showinfo("Correct!", f"{message}\n\nSaved your solution to {saved_path.relative_to(saved_path.parent.parent)}")
        else:
            messagebox.showwarning("Not quite", message)

    def on_reset(self):
        if self.current_lesson is None:
            return
        if messagebox.askyesno("Reset code", "Discard your changes and restore the starter code?"):
            self.code_editor.delete("1.0", "end")
            self.code_editor.insert("1.0", self.current_lesson["starter_code"])

    def on_show_hint(self):
        if self.current_lesson is None:
            return
        hint = self.current_lesson.get("hint", "No hint available for this lesson — check the explanation above for a worked example.")
        messagebox.showinfo("Hint", hint)

    def on_show_stats(self):
        data = load_progress_data()
        streak = compute_streak(data["history"])
        active_days = len(data["history"])
        total_completions = sum(len(v) for v in data["history"].values())

        stats_window = tk.Toplevel(self.root)
        stats_window.title("My Stats")
        stats_window.geometry("320x220")

        lines = [
            f"Lessons completed: {len(self.completed)} / {len(self.lessons)}",
            f"Current streak: {streak} day{'s' if streak != 1 else ''}",
            f"Days you've practiced: {active_days}",
            f"Total lesson completions logged: {total_completions}",
        ]
        ttk.Label(stats_window, text="\n".join(lines), justify="left", padding=16, font=("Segoe UI", 10)).pack(anchor="w")
        ttk.Button(stats_window, text="Close", command=stats_window.destroy).pack(pady=(0, 12))


def launch():
    root = tk.Tk()
    PythonPracticeProgramApp(root)
    root.mainloop()
