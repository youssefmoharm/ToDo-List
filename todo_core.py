"""Task storage, validation and ordering for the Todo List app (no tkinter, so it is testable)."""

from __future__ import annotations

import json
import os
import tempfile
from datetime import date, datetime
from pathlib import Path

PRIORITY_ORDER = {"High": 1, "Medium": 2, "Low": 3}
FILTERS = ("All", "Pending", "Completed")
MAX_NAME_LENGTH = 200


def normalise_deadline(value: str) -> str:
    """Return the deadline as zero-padded YYYY-MM-DD, '' for none.

    Raises ValueError for anything that is not a real date. Zero-padding matters:
    the original app compared strings, so '2025-1-20' sorted after '2025-10-01'.
    """
    value = (value or "").strip()
    if not value:
        return ""
    return datetime.strptime(value, "%Y-%m-%d").date().isoformat()


def make_task(name: str, priority: str = "Medium", deadline: str = "") -> dict:
    name = (name or "").strip()
    if not name:
        raise ValueError("Task name cannot be empty!")
    if len(name) > MAX_NAME_LENGTH:
        raise ValueError(f"Task name must be at most {MAX_NAME_LENGTH} characters.")
    if priority not in PRIORITY_ORDER:
        raise ValueError(f"Priority must be one of {', '.join(PRIORITY_ORDER)}.")
    try:
        deadline = normalise_deadline(deadline)
    except ValueError:
        raise ValueError("Invalid date format! Use YYYY-MM-DD.") from None
    return {"name": name, "priority": priority, "deadline": deadline, "completed": False}


def _clean(raw) -> dict | None:
    """Repair one loaded task, or drop it if it is unusable."""
    if not isinstance(raw, dict) or not str(raw.get("name", "")).strip():
        return None
    priority = raw.get("priority") if raw.get("priority") in PRIORITY_ORDER else "Medium"
    try:
        deadline = normalise_deadline(str(raw.get("deadline") or ""))
    except ValueError:
        deadline = ""
    return {
        "name": str(raw["name"]).strip()[:MAX_NAME_LENGTH],
        "priority": priority,
        "deadline": deadline,
        "completed": bool(raw.get("completed", False)),
    }


def load_tasks(path: str | Path) -> list[dict]:
    """Load tasks; a missing or corrupt file gives an empty list instead of a crash."""
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (FileNotFoundError, json.JSONDecodeError, UnicodeDecodeError):
        return []
    if not isinstance(data, list):
        return []
    return [t for t in (_clean(x) for x in data) if t is not None]


def save_tasks(path: str | Path, tasks: list[dict]) -> None:
    """Write atomically so a crash mid-save cannot wipe the list."""
    path = Path(path)
    fd, tmp = tempfile.mkstemp(dir=path.parent or ".", prefix=".todo-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(tasks, fh, indent=2, ensure_ascii=False)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def sort_key(task: dict):
    # Pending first, then priority, then earliest deadline; tasks with no deadline go last.
    return (task["completed"], PRIORITY_ORDER[task["priority"]], task["deadline"] or "9999-99-99")


def visible_tasks(tasks: list[dict], filter_type: str) -> list[tuple[int, dict]]:
    """(index, task) pairs to show, in display order. Indexes refer to ``tasks``."""
    if filter_type not in FILTERS:
        raise ValueError(f"Unknown filter: {filter_type}")
    rows = [
        (i, t)
        for i, t in enumerate(tasks)
        if filter_type == "All" or (filter_type == "Completed") == t["completed"]
    ]
    return sorted(rows, key=lambda pair: sort_key(pair[1]))


def describe(task: dict, today: date | None = None) -> str:
    today_s = (today or date.today()).isoformat()
    text = f"{task['name']} ({task['priority']})"
    if task["completed"]:
        return text + " ✓"
    if task["deadline"]:
        label = "Overdue" if task["deadline"] < today_s else "Due"
        text += f" [{label}: {task['deadline']}]"
    return text


def is_overdue(task: dict, today: date | None = None) -> bool:
    return bool(task["deadline"]) and not task["completed"] and task["deadline"] < (today or date.today()).isoformat()
