"""Enhanced Todo List: tkinter front end. Storage and ordering live in todo_core.py."""

import tkinter as tk
from functools import partial
from pathlib import Path
from tkinter import messagebox

from todo_core import FILTERS, describe, is_overdue, load_tasks, make_task, save_tasks, visible_tasks

SAVE_FILE = Path(__file__).resolve().parent / "todo_list.json"
PLACEHOLDERS = {"name": "Task name", "deadline": "YYYY-MM-DD (optional)"}


class TodoApp:
    def __init__(self, root: tk.Tk, save_file: Path = SAVE_FILE):
        self.root = root
        self.save_file = save_file
        self.tasks = load_tasks(save_file)
        self.current_filter = "All"

        root.title("Enhanced Todo List App")
        root.minsize(520, 300)

        input_frame = tk.Frame(root)
        input_frame.pack(pady=10, padx=10, fill="x")

        self.task_entry = self._entry_with_placeholder(input_frame, PLACEHOLDERS["name"], 28)
        self.deadline_entry = self._entry_with_placeholder(input_frame, PLACEHOLDERS["deadline"], 20)

        self.priority_var = tk.StringVar(value="Medium")
        tk.OptionMenu(input_frame, self.priority_var, "High", "Medium", "Low").pack(side="left", padx=5)
        tk.Button(input_frame, text="Add Task", command=self.add_task).pack(side="left", padx=5)
        self.task_entry.bind("<Return>", lambda _e: self.add_task())
        self.deadline_entry.bind("<Return>", lambda _e: self.add_task())

        filter_frame = tk.Frame(root)
        filter_frame.pack(pady=5)
        tk.Label(filter_frame, text="Filter Tasks:").pack(side="left", padx=5)
        self.filter_buttons = {}
        for name in FILTERS:
            btn = tk.Button(filter_frame, text=name, command=partial(self.set_filter, name))
            btn.pack(side="left", padx=5)
            self.filter_buttons[name] = btn

        self.task_frame = tk.Frame(root)
        self.task_frame.pack(pady=10, padx=10, fill="both", expand=True)
        self.refresh()

    # placeholder text that disappears on focus and is never saved as a value
    def _entry_with_placeholder(self, parent, text, width):
        entry = tk.Entry(parent, width=width, fg="grey")
        entry.insert(0, text)
        entry.placeholder = text

        def on_focus_in(_e):
            if entry.get() == text and entry.cget("fg") == "grey":
                entry.delete(0, tk.END)
                entry.config(fg="black")

        def on_focus_out(_e):
            if not entry.get():
                entry.insert(0, text)
                entry.config(fg="grey")

        entry.bind("<FocusIn>", on_focus_in)
        entry.bind("<FocusOut>", on_focus_out)
        entry.pack(side="left", padx=5)
        return entry

    @staticmethod
    def _value(entry) -> str:
        value = entry.get().strip()
        return "" if value == entry.placeholder and entry.cget("fg") == "grey" else value

    @staticmethod
    def _reset(entry) -> None:
        entry.delete(0, tk.END)
        entry.insert(0, entry.placeholder)
        entry.config(fg="grey")

    def add_task(self) -> None:
        try:
            task = make_task(self._value(self.task_entry), self.priority_var.get(), self._value(self.deadline_entry))
        except ValueError as exc:
            messagebox.showwarning("Input Error", str(exc))
            return
        self.tasks.append(task)
        self._save_and_refresh()
        self._reset(self.task_entry)
        self._reset(self.deadline_entry)
        self.root.focus()

    def remove_task(self, index: int) -> None:
        if messagebox.askyesno("Remove task", f"Remove “{self.tasks[index]['name']}”?"):
            self.tasks.pop(index)
            self._save_and_refresh()

    def mark_complete(self, index: int) -> None:
        self.tasks[index]["completed"] = True
        self._save_and_refresh()

    def set_filter(self, name: str) -> None:
        self.current_filter = name
        self.refresh()

    def _save_and_refresh(self) -> None:
        try:
            save_tasks(self.save_file, self.tasks)
        except OSError as exc:
            messagebox.showerror("Save failed", f"Could not save tasks: {exc}")
        self.refresh()

    def refresh(self) -> None:
        for name, btn in self.filter_buttons.items():
            btn.config(relief="sunken" if name == self.current_filter else "raised")
        for widget in self.task_frame.winfo_children():
            widget.destroy()

        rows = visible_tasks(self.tasks, self.current_filter)
        if not rows:
            tk.Label(self.task_frame, text="No tasks here yet.", fg="grey").pack(pady=10)
        for index, task in rows:
            row = tk.Frame(self.task_frame)
            row.pack(fill="x", pady=2)
            colour = "red" if is_overdue(task) else ("grey" if task["completed"] else "black")
            tk.Label(row, text=describe(task), anchor="w", fg=colour).pack(side="left", fill="x", expand=True)
            tk.Button(row, text="Remove", command=partial(self.remove_task, index)).pack(side="right", padx=5)
            if not task["completed"]:
                tk.Button(row, text="Complete", command=partial(self.mark_complete, index)).pack(side="right", padx=5)


def main() -> None:
    root = tk.Tk()
    TodoApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
