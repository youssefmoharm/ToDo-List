"""Builds the real tkinter window (needs a display; CI uses xvfb)."""

import sys
from pathlib import Path

import pytest

tk = pytest.importorskip("tkinter")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import main  # noqa: E402


@pytest.fixture
def app(tmp_path, monkeypatch):
    try:
        root = tk.Tk()
    except tk.TclError:
        pytest.skip("no display available")
    root.withdraw()
    monkeypatch.setattr(main.messagebox, "showwarning", lambda *a, **k: None)
    monkeypatch.setattr(main.messagebox, "askyesno", lambda *a, **k: True)
    a = main.TodoApp(root, save_file=tmp_path / "todo.json")
    yield a
    root.destroy()


def test_placeholders_are_not_saved_as_tasks(app):
    app.add_task()  # fields still show placeholder text
    assert app.tasks == []


def test_add_complete_remove(app):
    app.task_entry.delete(0, "end")
    app.task_entry.config(fg="black")
    app.task_entry.insert(0, "Write report")
    app.add_task()
    assert [t["name"] for t in app.tasks] == ["Write report"]
    assert main.load_tasks(app.save_file)[0]["name"] == "Write report"
    app.mark_complete(0)
    assert app.tasks[0]["completed"]
    app.remove_task(0)
    assert app.tasks == [] and main.load_tasks(app.save_file) == []
