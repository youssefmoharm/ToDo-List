# ToDo-List
The Enhanced Todo List App is a Python-based GUI application that helps users manage tasks. It allows adding tasks with priorities, setting deadlines, and filtering tasks by status (All, Pending, Completed). Tasks are sorted by priority and deadline, with overdue tasks highlighted. Tasks are saved to a file for persistence.

[![CI](https://github.com/youssefmoharm/ToDo-List/actions/workflows/ci.yml/badge.svg)](https://github.com/youssefmoharm/ToDo-List/actions/workflows/ci.yml)

## Run it

Python 3.10+ with tkinter (included with the python.org installers; on Debian/Ubuntu run `sudo apt install python3-tk`). No other packages are needed.

```bash
python main.py
```

Type a task, optionally a deadline (`YYYY-MM-DD`), pick a priority and press **Add Task** or Enter. Overdue tasks are shown in red. Tasks are saved to `todo_list.json` next to `main.py`.

## How it is organised

| File | What it does |
|---|---|
| `todo_core.py` | Validation, loading/saving (atomic writes, repairs bad entries), sorting, filtering and overdue logic. No tkinter, fully unit tested. |
| `main.py` | The tkinter window. |
| `tests/` | pytest suite: 16 core tests plus a GUI smoke test that runs under `xvfb-run` in CI. |

```bash
pip install pytest
pytest -q
```
