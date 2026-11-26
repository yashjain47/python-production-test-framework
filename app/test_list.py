# from PyQt5.QtWidgets import QListWidgetItem
# from communication.signals import signals
# from PyQt5.QtGui import QColor

# class TestCaseList:

#     def __init__(self, window, all_path=None):

#         self.window = window
#         self.items = {}
#         signals.current_step.connect(self.current_step)
#         signals.step_finished.connect(self.step_finished)
#         signals.test_plan_loaded.connect(self.load_steps)

#     # ----------------------------

#     def load_steps(self, steps):
#         self.window.testcase_list.clear()
#         self.items.clear()

#         for step in steps:
#             name = step.name
#             item = QListWidgetItem(f"□ {name}")
#             item.setForeground(QColor("#616161"))
#             self.window.testcase_list.addItem(item)
#             self.items[name] = item

#     # ----------------------------

#     # def current_step(self, name):
#     #     item = self.items.get(name)
#     #     item.setForeground(QColor("#1E88E5"))
#     #     if item:
#     #         item.setText(f"▶ {name}")

#     #     row = self.window.testcase_list.row(item)
#     #     self.window.testcase_list.scrollToItem(item)
#     #     self.window.testcase_list.setCurrentRow(row)


#     def current_step(self, name):

#         item = self.items.get(name)

#         if item is None:
#             return

#         item.setForeground(QColor("#1E88E5"))
#         item.setText(f"▶ {name}")

#         row = self.window.testcase_list.row(item)
#         self.window.testcase_list.scrollToItem(item)
#         self.window.testcase_list.setCurrentRow(row)

#     # ----------------------------

#     def step_finished(self, data):

#         name = data["name"]
#         result = data["result"]

#         item = self.items.get(name)

#         if item is None:
#             return

#         colors = {
#             "PASS": QColor("#2E7D32"),      # Green
#             "FAIL": QColor("#D32F2F"),      # Red
#             "ERROR": QColor("#8E24AA"),     # Purple
#             "TIMEOUT": QColor("#FB8C00")    # Orange
#         }

#         symbols = {
#             "PASS": "✔",
#             "FAIL": "✖",
#             "ERROR": "⚠",
#             "TIMEOUT": "⏰"
#         }

#         item.setForeground(colors.get(result, QColor("#616161")))
#         item.setText(f"{symbols.get(result, '?')} {name}")















from PyQt5.QtWidgets import QListWidgetItem
from PyQt5.QtGui import QColor

from communication.signals import signals


class TestCaseList:
    """Maintains a separate test-case display for every DUT slot."""

    def __init__(self, window, all_path=None):
        self.window = window
        self.active_slot = 1
        self.slot_items = {}
        self.slot_steps = {}

        signals.current_step.connect(self.current_step)
        signals.step_finished.connect(self.step_finished)
        signals.test_plan_loaded.connect(self.load_steps)

    @staticmethod
    def _slot(payload):
        if not isinstance(payload, dict):
            return 1
        value = payload.get("slot_id", payload.get("slot", 1))
        try:
            return int(value)
        except (TypeError, ValueError):
            return 1

    def set_active_slot(self, slot_id):
        self.active_slot = int(slot_id)
        self._render_slot(self.active_slot)

    def load_steps(self, steps):
        names = []
        for step in steps:
            name = getattr(step, "name", None)
            if name is None and isinstance(step, dict):
                name = step.get("name", step.get("test_name", ""))
            if name:
                names.append(str(name))

        # The loaded plan is common to each DUT, but each DUT
        # receives its own independent item/result state.
        count = getattr(
            getattr(self.window, "station_manager", None),
            "dut_count",
            1,
        )

        for slot_id in range(1, count + 1):
            self.slot_steps[slot_id] = list(names)
            self.slot_items[slot_id] = {
                name: {"state": "WAITING"}
                for name in names
            }

        self._render_slot(self.active_slot)

    def current_step(self, payload):
        if isinstance(payload, str):
            slot_id = 1
            name = payload
        else:
            slot_id = self._slot(payload)
            name = payload.get(
                "test_name",
                payload.get("step_name", payload.get("name", "")),
            )

        name = str(name)
        slot = self.slot_items.setdefault(slot_id, {})
        if name not in slot:
            slot[name] = {"state": "WAITING"}

        slot[name]["state"] = "RUNNING"

        if slot_id == self.active_slot:
            self._render_slot(slot_id)
            
            

    def step_finished(self, payload):
        if not isinstance(payload, dict):
            return

        slot_id = self._slot(payload)
        result_data = payload.get("result", {})

        if isinstance(result_data, dict):
            name = result_data.get(
                "test_name",
                payload.get("test_name", ""),
            )
            result = result_data.get("test_result", "ERROR")
        else:
            name = payload.get("test_name", "")
            result = str(result_data or "ERROR")

        name = str(name)
        result = str(result).upper()

        slot = self.slot_items.setdefault(slot_id, {})
        slot.setdefault(name, {})["state"] = result

        if slot_id == self.active_slot:
            self._render_slot(slot_id)
            
            

    def _render_slot(self, slot_id):
        self.window.testcase_list.clear()

        slot = self.slot_items.get(slot_id, {})
        names = self.slot_steps.get(slot_id, list(slot.keys()))

        styles = {
            "WAITING": ("□", "#616161"),
            "RUNNING": ("▶", "#1E88E5"),
            "PASS": ("✔", "#2E7D32"),
            "FAIL": ("✖", "#D32F2F"),
            "ERROR": ("⚠", "#8E24AA"),
            "TIMEOUT": ("⏰", "#FB8C00"),
            "ABORT": ("■", "#757575"),
            "SKIP": ("－", "#757575"),
        }

        for name in names:
            state = slot.get(name, {}).get("state", "WAITING")
            symbol, color = styles.get(state, ("□", "#616161"))

            item = QListWidgetItem(f"{symbol} {name}")
            item.setForeground(QColor(color))
            self.window.testcase_list.addItem(item)

            if state == "RUNNING":
                self.window.testcase_list.setCurrentItem(item)
                self.window.testcase_list.scrollToItem(item)
