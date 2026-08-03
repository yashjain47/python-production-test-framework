import json
from PyQt5.QtCore import Qt
from app.messagebox import MessageBox
from PyQt5.QtWidgets import (QFileDialog, QTableWidgetItem, QMessageBox)
from backend.config.config_manager import config_manager



class LimitsController:

    def __init__(self, page, window):

        self.page = page
        self.window = window
        self.status = window.status

        self.load()
        self.page.btn_import.clicked.connect(self.import_file)


    def load(self):

        self.page.table_limits.setRowCount(0)
        data = config_manager.limits()

        limits = data.get("limits", [])

        for row, item in enumerate(limits):

            self.page.table_limits.insertRow(row)

            self.page.table_limits.setItem(
                row,0,
                QTableWidgetItem(item["parameter"])
            )

            self.page.table_limits.setItem(
                row,1,
                QTableWidgetItem(str(item["minimum"]))
            )

            self.page.table_limits.setItem(
                row,2,
                QTableWidgetItem(str(item["maximum"]))
            )

            self.page.table_limits.setItem(
                row,3,
                QTableWidgetItem(item["unit"])
            )

            self.page.table_limits.setItem(
                row,4,
                QTableWidgetItem(str(item["retries"]))
            )

            enabled = QTableWidgetItem()

            enabled.setCheckState(
                Qt.Checked
                if item["enabled"]
                else Qt.Unchecked
            )

            self.page.table_limits.setItem(
                row,
                5,
                enabled
            )

        self.status.show("Limits loaded.")


    def save(self):

        try:

            limits = []

            rows = self.page.table_limits.rowCount()

            for row in range(rows):

                enabled = (
                    self.page.table_limits.item(row,5).checkState()
                    == Qt.Checked
                )

                limits.append({

                    "parameter":
                    self.page.table_limits.item(row,0).text(),

                    "minimum":
                    float(self.page.table_limits.item(row,1).text()),

                    "maximum":
                    float(self.page.table_limits.item(row,2).text()),

                    "unit":
                    self.page.table_limits.item(row,3).text(),

                    "retries":
                    int(self.page.table_limits.item(row,4).text()),

                    "enabled":
                    enabled

                })

            config_manager.save("limits", { "limits": limits})
            self.status.show("✔ Limits saved successfully.")

        except Exception as e:
            self.status.status.show("X Limits Settings not updated.")




    def restore_defaults(self):

        reply = MessageBox.question(
            self.window,
            "Restore",
            "Restore default limits?"
        )

        if reply != QMessageBox.Yes:
            return

        defaults = {

            "limits":[

                {
                    "parameter":"Voltage",
                    "minimum":11.5,
                    "maximum":12.5,
                    "unit":"V",
                    "retries":2,
                    "enabled":True
                },

                {
                    "parameter":"Current",
                    "minimum":1.45,
                    "maximum":1.60,
                    "unit":"A",
                    "retries":2,
                    "enabled":True
                },

                {
                    "parameter":"LED Flux",
                    "minimum":300,
                    "maximum":340,
                    "unit":"lm",
                    "retries":1,
                    "enabled":True
                }
            ]
        }

        config_manager.save("limits", defaults)
        self.load()
        self.status.show("✔ Default limits restored.")



    def import_file(self):

        filename, _ = QFileDialog.getOpenFileName(

            self.window,
            "Import Limits",
            "",
            "JSON (*.json)"
        )

        if not filename:
            return

        with open(filename,"r") as file:
            data = json.load(file)

        
        config_manager.save("limits", data)

        self.load()
        self.status.show("Limits imported successfully.")