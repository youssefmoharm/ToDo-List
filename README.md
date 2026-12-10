# Enhanced ToDo List

[![CI](https://github.com/youssefmoharm/ToDo-List/actions/workflows/ci.yml/badge.svg)](https://github.com/youssefmoharm/ToDo-List/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)

A desktop to-do app built with Python and tkinter. Add tasks with a priority and an optional deadline, mark them done, filter by status, and see overdue work highlighted. Tasks are saved to a JSON file between runs.

## Features

- **Priorities:** High, Medium or Low.
- **Deadlines:** optional, in `YYYY-MM-DD`. Real calendar dates are required, and they are stored zero-padded so they sort correctly.
- **Smart ordering:** pending tasks first, then by priority, then by earliest deadline. Tasks without a deadline come last.
- **Overdue highlighting:** overdue tasks are shown in red with an `[Overdue: …]` label.
- **Filters:** All, Pending or Completed. The active filter is highlighted.
- **Safe saving:** writes are atomic, and a missing or corrupt save file starts an empty list instead of crashing.
- **Keyboard friendly:** press Enter to add a task. Removing a task asks for confirmation.

## Getting started

Requires Python 3.10+ with tkinter. It is included with the python.org installers; on Debian/Ubuntu run `sudo apt install python3-tk`. No other packages are needed.

```bash
git clone https://github.com/youssefmoharm/ToDo-List.git
cd ToDo-List
python main.py
```

Tasks are saved in `todo_list.json` next to `main.py`.

## Running the tests

```bash
pip install pytest
pytest -q
```

There are 16 tests for the core logic and a GUI smoke test that opens the real window. GitHub Actions runs them on Python 3.11 to 3.13, with the GUI test under `xvfb-run`.

## Project structure

| File | Purpose |
|---|---|
| `main.py` | tkinter window (`TodoApp`) |
| `todo_core.py` | Validation, loading and saving, sorting, filtering and overdue logic (no tkinter, fully testable) |
| `todo_list.json` | Saved tasks |
| `tests/` | pytest suite |

### Save file format

```json
[
  {"name": "Study", "priority": "High", "deadline": "2025-01-20", "completed": false}
]
```

## Author

Youssef Moharm, [GitHub](https://github.com/youssefmoharm)
