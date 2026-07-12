# Python Practice Program

A tiny interactive app that teaches you Python by having you write real code
inside it — building from your first `print()` all the way to writing your
own scripts and mini-projects. One of the lessons even has you extend the
app's own curriculum.

## Run it

```bash
python main.py
```

No install needed — it only uses the Python standard library (`tkinter`).

## How it works

- The sidebar groups lessons by topic (Fundamentals, Control Flow, Data
  Structures, ...), basic to intermediate. Click a group to expand/collapse
  it, and a lesson to open it.
- Each lesson has a short explanation and a task. Type your solution in the
  code editor.
- **Run Code** just executes what you wrote and shows the output.
- **Show Hint** pops up a nudge if you're stuck.
- **Check My Work** runs your code and checks it against the lesson's
  criteria. Pass, and:
  - the lesson gets a checkmark, and the group's `(done/total)` count updates
  - your streak (consecutive days you've completed at least one lesson)
    updates in the sidebar
  - your passing solution is saved into `my_code/<lesson_id>.py`, so you
    build up a personal library of your own working code over time
- **View My Stats** shows a window with your completed count, current streak,
  days practiced, and total completions logged.

## Curriculum (59 lessons, basic → intermediate)

1. **Fundamentals** — print, variables, math, input, type conversion, style
2. **Control Flow** — if/elif/else, and/or/not, while, for, break/continue, nesting
3. **Data Structures** — lists, list methods, tuples, sets, dicts, comprehensions, nesting
4. **Functions & Code Organization** — params, return, defaults, *args/**kwargs, scope, lambdas, recursion
5. **Strings & Text Processing** — string methods, formatting, regex
6. **Files & Data** — text files, CSV, JSON, pathlib
7. **Error Handling & Debugging** — try/except, custom exceptions, debugging technique
8. **Object-Oriented Programming** — classes, attributes/methods, self, inheritance, class vs. instance vars, magic methods
9. **Modules & Standard Library** — importing, useful stdlib modules, writing your own module, venv/pip
10. **Intermediate Practical Skills** — CLI args, calling an API, basic testing, generators, decorators
11. **Capstone Mini-Projects** — to-do list, text adventure, file organizer, unit converter, data filtering, app design
12. **Bonus: Extend Python Practice Program** — add your own lesson to `lessons.json`

File I/O lessons write into a sandboxed `data/lesson_files/` folder (gitignored)
so your exercises never touch the rest of the project. `input()` is simulated
(always "types" `"Ada"`) since there's no real keyboard/stdin hookup inside
the code box — a real terminal script would use the actual `input()`.

## Architecture

```
python_practice_program/
├── main.py            # entry point
├── app/
│   ├── gui.py          # the Tkinter window: collapsible lesson tree, editor, output, stats
│   ├── runner.py        # executes learner code, captures stdout + variables
│   ├── checker.py       # decides pass/fail per lesson's "check" rule
│   ├── progress.py      # loads/saves completed lessons + daily history, computes streak
│   ├── snippets.py      # saves passing solutions into my_code/
│   └── sandbox.py       # the data/lesson_files/ scratch folder for file-IO lessons
├── data/
│   ├── lessons.json     # all lesson content, tagged with a "group" — this is the curriculum
│   ├── progress.json    # generated at runtime, gitignored
│   └── lesson_files/    # generated at runtime, gitignored
└── my_code/             # your saved passing solutions, one file per lesson
```

Everything a lesson needs — title, group, explanation, task, starter code,
hint, and how to check it — lives in `data/lessons.json`. `gui.py` just
renders whatever is in that file and groups it by `"group"`, so **adding a
lesson never requires touching the Python code.**

### Check types (used in each lesson's `"check"` field)

| type | meaning |
|---|---|
| `stdout_contains` | printed output must contain a substring |
| `stdout_equals` | printed output must match exactly |
| `var_equals` | a variable in the learner's code must equal a value (works for numbers, strings, lists, dicts — anything Python can `==`) |
| `var_len_equals` | `len(variable)` must equal a value |
| `file_contains` | a file written inside `data/lesson_files/` must contain a substring |
| `dict_has_keys` | a dict variable must have non-empty values for the given keys |
| `meta_lesson_count` | ignores the code editor; reloads `lessons.json` from disk and checks it has at least N entries |

That last one is what powers the final bonus lesson: instead of writing
code, you open `data/lessons.json` directly and add a new lesson object,
teaching you JSON structure and showing you that this "app" is just data + a
renderer — the same pattern used in the PyForge project's `prefabs.json`.

## Growing it further

Already done: the full 59-lesson curriculum above, collapsible topic groups,
a hint button, a streak/stats view, and a personal snippet library.

Ideas for what's next:
1. A difficulty tag or estimated time per lesson, shown in the sidebar.
2. Export `my_code/` as a single portfolio file to show off what you've learned.
3. A "random review" mode that re-serves an old lesson to reinforce it.
4. Wire the capstone mini-projects up into a real standalone script you run
   from the terminal (using actual `input()`/`sys.argv`), once you're ready
   to leave the sandbox.
