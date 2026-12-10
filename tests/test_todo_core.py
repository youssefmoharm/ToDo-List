import json
import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from todo_core import describe, is_overdue, load_tasks, make_task, normalise_deadline, save_tasks, visible_tasks  # noqa: E402


def test_deadline_is_zero_padded():
    assert normalise_deadline("2025-1-20") == "2025-01-20"
    assert normalise_deadline("") == ""


@pytest.mark.parametrize("bad", ["2025-02-30", "20-01-2025", "YYYY-MM-DD", "tomorrow"])
def test_invalid_deadlines_rejected(bad):
    with pytest.raises(ValueError):
        normalise_deadline(bad)


def test_make_task_validation():
    assert make_task("  Study  ", "High", "2025-1-5") == {
        "name": "Study", "priority": "High", "deadline": "2025-01-05", "completed": False,
    }
    with pytest.raises(ValueError, match="empty"):
        make_task("   ")
    with pytest.raises(ValueError, match="Priority"):
        make_task("x", "Urgent")
    with pytest.raises(ValueError, match="YYYY-MM-DD"):
        make_task("x", "Low", "2025/01/05")
    with pytest.raises(ValueError, match="at most"):
        make_task("x" * 500)


def test_sorting_uses_real_dates_not_strings():
    tasks = [make_task("oct", "High", "2025-10-01"), make_task("jan", "High", "2025-1-20")]
    order = [t["name"] for _, t in visible_tasks(tasks, "All")]
    assert order == ["jan", "oct"]  # the original string compare put "2025-1-20" after "2025-10-01"


def test_ordering_pending_then_priority_then_deadline():
    tasks = [
        make_task("low", "Low", "2025-01-01"),
        make_task("high-no-date", "High"),
        make_task("high-early", "High", "2025-01-01"),
        {**make_task("done", "High", "2024-01-01"), "completed": True},
    ]
    order = [t["name"] for _, t in visible_tasks(tasks, "All")]
    assert order == ["high-early", "high-no-date", "low", "done"]


def test_filters_keep_original_indexes():
    tasks = [make_task("a"), {**make_task("b"), "completed": True}, make_task("c")]
    assert [i for i, _ in visible_tasks(tasks, "Pending")] == [0, 2]
    assert [i for i, _ in visible_tasks(tasks, "Completed")] == [1]
    with pytest.raises(ValueError):
        visible_tasks(tasks, "Someday")


def test_overdue_and_description():
    today = date(2025, 1, 16)
    overdue = make_task("math", "Medium", "2025-1-15")
    due = make_task("data", "High", "2025-1-20")
    assert is_overdue(overdue, today) and not is_overdue(due, today)
    assert describe(overdue, today) == "math (Medium) [Overdue: 2025-01-15]"
    assert describe(due, today) == "data (High) [Due: 2025-01-20]"
    assert describe({**due, "completed": True}, today) == "data (High) ✓"


def test_save_and_load_round_trip(tmp_path):
    path = tmp_path / "todo.json"
    tasks = [make_task("Café ☕", "Low", "2025-03-01")]
    save_tasks(path, tasks)
    assert load_tasks(path) == tasks
    assert list(tmp_path.iterdir()) == [path]  # no temp files left behind


def test_load_repairs_old_and_bad_entries(tmp_path):
    path = tmp_path / "todo.json"
    path.write_text(json.dumps([
        {"name": "data", "priority": "High", "deadline": "2025-1-20", "completed": False},
        {"name": "weird", "priority": "Urgent", "deadline": "not a date"},
        {"name": ""},
        "garbage",
    ]))
    loaded = load_tasks(path)
    assert [t["name"] for t in loaded] == ["data", "weird"]
    assert loaded[0]["deadline"] == "2025-01-20"
    assert loaded[1] == {"name": "weird", "priority": "Medium", "deadline": "", "completed": False}


@pytest.mark.parametrize("content", ["", "{not json", '{"a": 1}'])
def test_corrupt_or_missing_file_gives_empty_list(tmp_path, content):
    path = tmp_path / "todo.json"
    assert load_tasks(path) == []
    path.write_text(content)
    assert load_tasks(path) == []


def test_committed_sample_file_loads():
    tasks = load_tasks(Path(__file__).resolve().parent.parent / "todo_list.json")
    assert tasks and all(t["deadline"] == "" or len(t["deadline"]) == 10 for t in tasks)
