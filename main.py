from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QFont, QKeySequence
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QHeaderView,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QToolBar,
    QVBoxLayout,
    QWidget,
)


DATA_FILE = Path(__file__).with_name("todos.json")


@dataclass
class Todo:
    title: str
    done: bool = False


class TodoWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("PySide6 ToDo")
        self.resize(560, 420)

        self.todos: list[Todo] = self.load_todos()

        self.input = QLineEdit()
        self.input.setPlaceholderText("Add a task")
        self.input.returnPressed.connect(self.add_todo)

        add_button = QPushButton("Add")
        add_button.clicked.connect(self.add_todo)

        input_layout = QHBoxLayout()
        input_layout.addWidget(self.input, 1)
        input_layout.addWidget(add_button)

        self.table = QTableWidget(0, 2)
        self.table.setHorizontalHeaderLabels(["Done", "Task"])
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.itemChanged.connect(self.on_item_changed)

        toolbar = QToolBar("Tasks")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)

        delete_action = QAction("Delete", self)
        delete_action.setShortcut(QKeySequence.StandardKey.Delete)
        delete_action.triggered.connect(self.delete_selected)
        toolbar.addAction(delete_action)

        clear_done_action = QAction("Clear Done", self)
        clear_done_action.triggered.connect(self.clear_done)
        toolbar.addAction(clear_done_action)

        layout = QVBoxLayout()
        layout.addLayout(input_layout)
        layout.addWidget(self.table, 1)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        self.render()

    def add_todo(self) -> None:
        title = self.input.text().strip()
        if not title:
            return

        self.todos.append(Todo(title=title))
        self.input.clear()
        self.save_todos()
        self.render()

    def delete_selected(self) -> None:
        row = self.table.currentRow()
        if row < 0:
            return

        del self.todos[row]
        self.save_todos()
        self.render()

    def clear_done(self) -> None:
        before = len(self.todos)
        self.todos = [todo for todo in self.todos if not todo.done]
        if len(self.todos) == before:
            QMessageBox.information(self, "ToDo", "No completed tasks to clear.")
            return

        self.save_todos()
        self.render()

    def on_item_changed(self, item: QTableWidgetItem) -> None:
        row = item.row()
        if row >= len(self.todos):
            return

        if item.column() == 0:
            self.todos[row].done = item.checkState() == Qt.CheckState.Checked
            self.save_todos()
            self.render()
        elif item.column() == 1:
            title = item.text().strip()
            if not title:
                self.table.blockSignals(True)
                item.setText(self.todos[row].title)
                self.table.blockSignals(False)
                return
            self.todos[row].title = title
            self.save_todos()

    def render(self) -> None:
        self.table.blockSignals(True)
        self.table.setRowCount(len(self.todos))

        for row, todo in enumerate(self.todos):
            done_item = QTableWidgetItem()
            done_item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsUserCheckable)
            done_item.setCheckState(Qt.CheckState.Checked if todo.done else Qt.CheckState.Unchecked)
            self.table.setItem(row, 0, done_item)

            title_item = QTableWidgetItem(todo.title)
            title_item.setFlags(title_item.flags() | Qt.ItemFlag.ItemIsEditable)
            font = title_item.font()
            font.setStrikeOut(todo.done)
            title_item.setFont(font)
            self.table.setItem(row, 1, title_item)

        self.table.blockSignals(False)

    @staticmethod
    def load_todos() -> list[Todo]:
        if not DATA_FILE.exists():
            return []

        try:
            rows = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return []

        return [
            Todo(title=str(row.get("title", "")).strip(), done=bool(row.get("done", False)))
            for row in rows
            if str(row.get("title", "")).strip()
        ]

    def save_todos(self) -> None:
        rows = [{"title": todo.title, "done": todo.done} for todo in self.todos]
        DATA_FILE.write_text(json.dumps(rows, indent=2), encoding="utf-8")


def main() -> None:
    app = QApplication(sys.argv)
    window = TodoWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
