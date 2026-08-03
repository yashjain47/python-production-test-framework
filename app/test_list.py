from PyQt5.QtWidgets import QListWidgetItem
from communication.signals import signals
from PyQt5.QtGui import QColor

class TestCaseList:

    def __init__(self, window, all_path=None):

        self.window = window
        self.items = {}
        signals.current_step.connect(self.current_step)
        signals.step_finished.connect(self.step_finished)
        signals.test_plan_loaded.connect(self.load_steps)

    # ----------------------------

    def load_steps(self, steps):
        self.window.testcase_list.clear()
        self.items.clear()

        for step in steps:
            name = step.name
            item = QListWidgetItem(f"□ {name}")
            item.setForeground(QColor("#616161"))
            self.window.testcase_list.addItem(item)
            self.items[name] = item

    # ----------------------------

    # def current_step(self, name):
    #     item = self.items.get(name)
    #     item.setForeground(QColor("#1E88E5"))
    #     if item:
    #         item.setText(f"▶ {name}")

    #     row = self.window.testcase_list.row(item)
    #     self.window.testcase_list.scrollToItem(item)
    #     self.window.testcase_list.setCurrentRow(row)


    def current_step(self, name):

        item = self.items.get(name)

        if item is None:
            return

        item.setForeground(QColor("#1E88E5"))
        item.setText(f"▶ {name}")

        row = self.window.testcase_list.row(item)
        self.window.testcase_list.scrollToItem(item)
        self.window.testcase_list.setCurrentRow(row)

    # ----------------------------

    def step_finished(self, data):

        name = data["name"]
        result = data["result"]

        item = self.items.get(name)

        if item is None:
            return

        colors = {
            "PASS": QColor("#2E7D32"),      # Green
            "FAIL": QColor("#D32F2F"),      # Red
            "ERROR": QColor("#8E24AA"),     # Purple
            "TIMEOUT": QColor("#FB8C00")    # Orange
        }

        symbols = {
            "PASS": "✔",
            "FAIL": "✖",
            "ERROR": "⚠",
            "TIMEOUT": "⏰"
        }

        item.setForeground(colors.get(result, QColor("#616161")))
        item.setText(f"{symbols.get(result, '?')} {name}")