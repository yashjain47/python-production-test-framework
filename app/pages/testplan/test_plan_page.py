import json
import shutil
from pathlib import Path
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (QTableWidgetItem, QFileDialog,)

from app.messagebox import MessageBox
from app.pages.testplan.add_test_dialog import AddTestDialog


class TestPlanController:

    def __init__(self, page, window):

        self.page = page
        self.window = window
        self.status = window.status

        self.production_file = (
            Path(__file__).resolve().parents[3]
            / "testplans"
            / "production.json"
        )

        self.load_plan()

        self.page.btn_add.clicked.connect(self.add_testcase)
        self.page.btn_remove.clicked.connect(self.remove_testcase)

        self.page.btn_up.clicked.connect(self.move_up)
        self.page.btn_down.clicked.connect(self.move_down)

        self.page.btn_import.clicked.connect(self.import_plan)
        self.page.btn_export.clicked.connect(self.export_plan)

        self.page.table_test_plan.doubleClicked.connect(self.edit_testcase)
        self.page.btn_refresh.clicked.connect(self.refresh_scripts)

        self.window.btn_save.clicked.connect(self.save_plan)



    def load_plan(self):

        with open(self.production_file, encoding="utf-8") as f:
            self.plan = json.load(f)

        # SETTING STAGE NAME IN UI
        self.stage_name = str(self.plan.get("stages", {})[0].get("stage", "Not Found"))
        self.page.lbl_stage_name.setText(self.stage_name)

        #SHOWING DATA IN UI TABLE 
        self.populate_table()

    def populate_table(self):

        table = self.page.table_test_plan
        tests = []

        for stage in self.plan["stages"]:
            tests.extend(stage["tests"])

        table.setRowCount(len(tests))

        for row, test in enumerate(tests):

            enabled = QTableWidgetItem()
            enabled.setFlags(Qt.ItemIsEnabled | Qt.ItemIsUserCheckable)
            enabled.setCheckState(Qt.Checked if test["enabled"] else Qt.Unchecked)

            ifexit = QTableWidgetItem()
            ifexit.setFlags(Qt.ItemIsEnabled | Qt.ItemIsUserCheckable)
            ifexit.setCheckState(Qt.Checked if test["exit_if_fail"] else Qt.Unchecked)

            mac = QTableWidgetItem()
            mac.setFlags(Qt.ItemIsEnabled | Qt.ItemIsUserCheckable)
            mac.setCheckState(Qt.Checked if test["mac_required"] else Qt.Unchecked)


            table.setItem(row, 0, enabled)
            table.setItem(row, 1, QTableWidgetItem(test["name"]))
            table.setItem(row, 2, QTableWidgetItem(str(test["retry"])))
            table.setItem(row, 3, QTableWidgetItem(str(test["timeout"])))
            table.setItem(row, 4, ifexit)
            table.setItem(row, 5, QTableWidgetItem(str(test["delay_before"])))
            table.setItem(row, 6, QTableWidgetItem(", ".join(test.get("instruments", []))),)
            table.setItem(row, 7, mac)
        
        table.resizeColumnsToContents()
        table.horizontalHeader().setStretchLastSection(True)

    def save_plan(self):

        table = self.page.table_test_plan
        tests = []


        # UPDATING VALUES
        for row in range(table.rowCount()):

            # CHECKS FOR INVALID VALUES
            name = table.item(row,1).text().strip()
            if not name:
                MessageBox.warning(self.window, "ERROR", f"Row {row+1}: Test name cannot be empty.")
                return
            

            retry = int(table.item(row,2).text())
            if retry < 1:
                MessageBox.warning(self.window, "ERROR", f"{name}: Retry must be >= 1")
                return


            timeout = int(table.item(row,3).text())
            if timeout <= 0:
                MessageBox.warning(self.window, "ERROR", f"{name}: Timeout must be greater than zero.")
                return
            

            enabled = (table.item(row, 0).checkState() == Qt.Checked)
            ifexit = (table.item(row, 4).checkState() == Qt.Checked)
            mac = (table.item(row, 7).checkState() == Qt.Checked)

            test = {

                "name"          : table.item(row, 1).text(),
                "enabled"       : enabled,
                "retry"         : int(table.item(row, 2).text()),
                "timeout"       : int(table.item(row, 3).text()),
                "exit_if_fail"  : ifexit,
                "delay_before"  : int(table.item(row, 5).text()),
                "instruments"   : [x.strip() for x in table.item(row, 6).text().split(",") if x.strip()],
                "mac_required"  : mac
            }

            tests.append(test)



        data = { "stages": [{ "stage": self.page.lbl_stage_name.text(), "tests": tests}]}



        with open(self.production_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

        MessageBox.info(self.window, "Saved", "✅ Plan Saved Successfully.")



    def insert_test(self, test):
        
        table = self.page.table_test_plan
        row = table.rowCount()
        table.insertRow(row)

        enabled = QTableWidgetItem()
        enabled.setFlags(Qt.ItemIsEnabled | Qt.ItemIsUserCheckable)
        enabled.setCheckState(Qt.Checked if test["enabled"] else Qt.Unchecked)

        ifexit = QTableWidgetItem()
        ifexit.setFlags(Qt.ItemIsEnabled | Qt.ItemIsUserCheckable)
        ifexit.setCheckState(Qt.Checked if test["exit_if_fail"] else Qt.Unchecked)

        mac = QTableWidgetItem()
        mac.setFlags(Qt.ItemIsEnabled | Qt.ItemIsUserCheckable)
        mac.setCheckState(Qt.Checked if test["mac_required"] else Qt.Unchecked)

        table.setItem(row, 0, enabled)
        table.setItem(row, 1, QTableWidgetItem(test["name"]))
        table.setItem(row, 2, QTableWidgetItem(str(test["retry"])))
        table.setItem(row, 3, QTableWidgetItem(str(test["timeout"])))
        table.setItem(row, 4, ifexit)
        table.setItem(row, 5, QTableWidgetItem(str(test["delay_before"])))
        table.setItem(row, 6, QTableWidgetItem(", ".join(test["instruments"])),)
        table.setItem(row, 7, mac)

        table.resizeColumnsToContents()

    def add_testcase(self):

        dialog = AddTestDialog()

        if not dialog.exec():
            return

        test = dialog.get_test()

        if self.test_exists(test["name"]):
            MessageBox.warning(self.window, "Duplicate", f"{test['name']} already exists.")
            return

        self.insert_test(test)

    def test_exists(self, name):

        table = self.page.table_test_plan

        for row in range(table.rowCount()):
            item = table.item(row,1)
            if item.text().lower() == name.lower():
                return True

        return False

    def remove_testcase(self):

        table = self.page.table_test_plan
        row = table.currentRow()
        if row < 0:
            MessageBox.warning(self.window, "Delete", "Select testcase.")
            return

        table.removeRow(row)

    def move_up(self):

        table = self.page.table_test_plan
        row = table.currentRow()
        if row <= 0:
            return

        for column in range(table.columnCount()):

            upper = table.takeItem(row-1, column)
            current = table.takeItem(row, column)

            table.setItem(row-1, column, current)
            table.setItem(row, column, upper)

        table.selectRow(row-1)

    def move_down(self):

        table = self.page.table_test_plan
        row = table.currentRow()
        if row < 0:
            return

        if row >= table.rowCount()-1:
            return

        for column in range(table.columnCount()):

            lower = table.takeItem(row+1,column)
            current = table.takeItem(row,column)

            table.setItem(row+1,column,current)
            table.setItem(row,column,lower)

        table.selectRow(row+1)



    def import_plan(self):

        file_name, _ = QFileDialog.getOpenFileName(self.window, "Import Production Plan", "", "JSON (*.json)" )

        if not file_name:
            return

        with open(file_name, encoding="utf-8") as f:
            self.plan = json.load(f)

        self.populate_table()
        MessageBox.info(self.window, "Import", "✅ Plan imported.")

    def export_plan(self):

        file_name, _ = QFileDialog.getSaveFileName(self.window, "Export Production Plan", "production.json", "JSON (*.json)")

        if not file_name:
            return

        self.save_plan()
        shutil.copy(self.production_file, file_name)
        MessageBox.info(self.window, "Export", "Production plan exported.")



    def edit_testcase(self):

        row = self.page.table_test_plan.currentRow()

        if row < 0:
            return

        dialog = AddTestDialog()
        dialog.load_existing(self.read_row(row))

        if dialog.exec():
            self.update_row(row, dialog.get_test())

    def read_row(self,row):

        table = self.page.table_test_plan

        return {
            "name"          : table.item(row,1).text(),
            "enabled"       : table.item(row,0).checkState()==Qt.Checked,
            "retry"         : int(table.item(row,2).text()),
            "timeout"       : int(table.item(row,3).text()),
            "exit_if_fail"  : table.item(row,4).checkState()==Qt.Checked,
            "delay_before"  : int(table.item(row,5).text()),
            "instruments"   : [x.strip() for x in table.item(row,6).text().split(",") if x.strip() ],
            "mac_required"  : table.item(row,7).checkState()==Qt.Checked,
        }

    def update_row(self,row,test):

        table=self.page.table_test_plan

        table.item(row, 0).setCheckState(Qt.Checked if test["enabled"] else Qt.Unchecked )
        table.item(row, 1).setText(test["name"])
        table.item(row, 2).setText(str(test["retry"]))
        table.item(row, 3).setText(str(test["timeout"]))
        table.item(row, 4).setText(Qt.Checked if test["exit_if_fail"] else Qt.Unchecked )
        table.item(row, 5).setText(str(test["delay_before"]) )
        table.item(row, 6).setText(", ".join(test["instruments"]))
        table.item(row, 7).setText(  Qt.Checked if test["mac_required"] else Qt.Unchecked)


    def refresh_scripts(self):

        # dialog = AddTestDialog()
        MessageBox.info(self.window, "Refresh", "Script list refreshed.\nNew scripts will appear when you click Add.")

