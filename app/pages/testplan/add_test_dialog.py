import inspect
import importlib
from pathlib import Path

from PyQt5 import uic
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (QDialog, QListWidgetItem,)

from backend.config.config_manager import config_manager
from app.messagebox import MessageBox



class AddTestDialog(QDialog):

    def __init__(self):

        super().__init__()

        ui = (
            Path(__file__).parent.parent.parent.parent
            / "ui"
            / "settings"
            / "add_test_dialog.ui"
        )


        uic.loadUi(str(ui), self)

        self.setWindowTitle("Add Test Case")
        self.load_scripts()
        self.load_instruments()

        self.chk_enabled.setChecked(True)
        self.chk_exit_if_fail.setChecked(True)

        self.spn_retry.setValue(3)
        self.spn_timeout.setValue(60)
        self.spn_delay.setValue(0)

        self.btn_ok.clicked.connect(self.accept_dialog)
        self.btn_cancel.clicked.connect(self.reject)


    def load_scripts(self):

        scripts = (Path(__file__).resolve().parents[3] / "scripts")

        print("scripts ",scripts)
        self.cmb_testcase.clear()

        for file in sorted(scripts.glob("*.py")):

            if file.stem.startswith("_"):
                continue

            # print("file.stem", file.stem)
            module_name = file.stem
            module = importlib.import_module(f"scripts.{module_name}")

            expected_name = module_name.lower()

            for name, obj in inspect.getmembers(module, inspect.isfunction):

                # Ignore imported functions
                if obj.__module__ != module.__name__:
                    continue

                # Function name must match file name (case-insensitive)
                if name.lower() == expected_name:
                    self.cmb_testcase.addItem(name)
                    # print("Added", name)
                    break



    def load_instruments(self):

        self.list_instruments.clear()
        instruments = config_manager.instrument_names()

        for instrument in instruments:

            if isinstance(instrument, dict):
                name = instrument.get("instrument", "")
            else:
                name = str(instrument)

            item = QListWidgetItem(name)
            item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
            item.setCheckState(Qt.Unchecked)
            self.list_instruments.addItem(item)



    def selected_instruments(self):

        result = []
        for row in range(self.list_instruments.count()):

            item = self.list_instruments.item(row)
            if item.checkState() == Qt.Checked:
                result.append(item.text())

        return result
    

    def accept_dialog(self):

        name = self.cmb_testcase.currentText().strip()
        if not name:
            MessageBox.warning(self, "Invalid", "Please select testcase.")
            return

        self.accept()



    def get_test(self):

        return {
            "name"          : self.cmb_testcase.currentText(),
            "enabled"       : self.chk_enabled.isChecked(),
            "retry"         : self.spn_retry.value(),
            "timeout"       : self.spn_timeout.value(),
            "exit_if_fail"  : self.chk_exit_if_fail.isChecked(),
            "delay_before"  : self.spn_delay.value(),
            "instruments"   : self.selected_instruments(),
            "mac_required"  : self.chk_mac_required.isChecked(),
        }
    

    
    def load_existing(self, test):

        index = self.cmb_testcase.findText(test["name"])

        if index >= 0:
            self.cmb_testcase.setCurrentIndex(index)

        self.chk_enabled.setChecked(test["enabled"])
        self.chk_exit_if_fail.setChecked(test["exit_if_fail"])
        self.chk_mac_required.setChecked(test["mac_required"])

        self.spn_retry.setValue(test["retry"])
        self.spn_timeout.setValue(test["timeout"])
        self.spn_delay.setValue(test["delay_before"])

        selected = set(test["instruments"])

        for i in range(self.list_instruments.count()):

            item = self.list_instruments.item(i)

            if item.text() in selected:
                item.setCheckState(Qt.Checked)
            else:
                item.setCheckState(Qt.Unchecked)


