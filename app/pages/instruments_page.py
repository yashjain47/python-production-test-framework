# from app.messagebox import MessageBox
# from backend.config.config_manager import config_manager
# from PyQt5.QtWidgets import (QTableWidgetItem, QHeaderView)
# from instruments.common.instrument_manager import instrument_manager

# class InstrumentController:

#     def __init__(self, page, window):

#         self.page = page
#         self.window = window
#         self.status = window.status
        
#         self.load()

#         self.page.btn_connect.clicked.connect(self.connect_all)
#         self.page.btn_disconnect.clicked.connect(self.disconnect_all)
#         self.page.btn_refresh.clicked.connect(self.refresh)
#         self.page.btn_identify.clicked.connect(self.identify)
#         self.page.btn_test.clicked.connect(self.test_selected)



#     def load(self):

#         header = self.page.table_instruments.horizontalHeader()
#         header.setSectionResizeMode(QHeaderView.ResizeToContents)
#         header.setStretchLastSection(False)

#         data = config_manager.instruments()

#         self.page.spn_connection_timeout.setValue(
#             data.get("connection_timeout",10)
#         )

#         self.page.spn_measurement_timeout.setValue(
#             data.get("measurement_timeout",15)
#         )

#         self.page.spn_reconnect_timeout.setValue(
#             data.get("reconnect_count",3)
#         )

#         self.page.chk_instrument.setChecked(
#             data.get(
#                 "auto_connect_instruments",
#                 True
#             )
#         )

#         table = self.page.table_instruments
#         table.setRowCount(0)

#         for row,item in enumerate(data["instruments"]):

#             table.insertRow(row)

#             table.setItem(row,0,QTableWidgetItem(item["instrument"]))
#             table.setItem(row,1,QTableWidgetItem(item["driver"]))
#             table.setItem(row,2,QTableWidgetItem(item["resource"]))
#             table.setItem(row,3,QTableWidgetItem(item["status"]))
#             table.setItem(row,4,QTableWidgetItem(str(item["simulation"])))

#         self.status.show("Changes discarded.")


#     def save(self):
            
#         try:

#             table = self.page.table_instruments

#             instruments=[]

#             for row in range(table.rowCount()):

#                 instruments.append({

#                     "instrument":table.item(row,0).text(),
#                     "driver":table.item(row,1).text(),
#                     "resource":table.item(row,2).text(),
#                     "status":table.item(row,3).text(),
#                     "simulation":table.item(row,4).text()=="True"

#                 })

#             data={
#                 "connection_timeout":
#                     self.page.spn_connection_timeout.value(),

#                 "measurement_timeout":
#                     self.page.spn_measurement_timeout.value(),

#                 "reconnect_count":
#                     self.page.spn_reconnect_timeout.value(),

#                 "instruments":instruments,

#                 "auto_connect_instruments": self.page.chk_instrument.isChecked()

#             }

#             config_manager.save("instruments",data)
#             self.status.show("✔ Instrument settings saved.")

#         except Exception as e:
#             self.status.show("X Instruments Settings not updated.")


#     def restore_defaults(self):

#         self.page.spn_connection_timeout.setValue(10)
#         self.page.spn_measurement_timeout.setValue(15)
#         self.page.spn_reconnect_timeout.setValue(3)
#         self.page.chk_instrument.setChecked(True)


#         self.load()
#         self.status.show("Default values restored.")


#     def connect_all(self):

#         try:

#             instrument_manager.connect_all()
#             self.refresh()
#             self.status.show("All instruments connected.")

#         except Exception as e:

#             MessageBox.critical(
#                 self.window,
#                 "Connection Error",
#                 str(e)
#             )


#     def disconnect_all(self):

#         instrument_manager.disconnect_all()
#         self.refresh()
#         self.status.show("Disconnected.")


#     def refresh(self):

#         table=self.page.table_instruments

#         for row in range(table.rowCount()):
#             name=table.item(row,0).text()
#             status=instrument_manager.status(name)
#             table.setItem(row, 3, QTableWidgetItem(status))

#         self.status.show("Instrument status refreshed.")


#     def identify(self):

#         row=self.page.table_instruments.currentRow()
#         if row<0:
#             return

#         name=self.page.table_instruments.item(row,0).text()
#         identity=instrument_manager.identify(name)

#         MessageBox.info(
#             self.window,
#             "Instrument",
#             identity
#         )




#     def test_selected(self):

#         row=self.page.table_instruments.currentRow()

#         if row<0:
#             return

#         name=self.page.table_instruments.item(row,0).text()
#         ok=instrument_manager.self_test(name)

#         if ok:
#             MessageBox.info(
#                 self.window,
#                 "Self Test",
#                 "PASS"
#             )

#         else:
#             MessageBox.warning(
#                 self.window,
#                 "Self Test",
#                 "FAIL"
#             )












from app.messagebox import MessageBox
from backend.config.config_manager import config_manager
from PyQt5.QtWidgets import QTableWidgetItem, QHeaderView
from instruments.common.instrument_manager import instrument_manager


class InstrumentController:

    def __init__(self, page, window):

        self.page = page
        self.window = window
        self.status = window.status

        self.load()

        self.page.btn_connect.clicked.connect(self.connect_all)
        self.page.btn_connect_selected.clicked.connect(
            self.connect_selected
        )
        self.page.btn_disconnect.clicked.connect(
            self.disconnect_all
        )
        self.page.btn_refresh.clicked.connect(self.refresh)
        self.page.btn_identify.clicked.connect(self.identify)
        self.page.btn_test.clicked.connect(self.test_selected)

    # --------------------------------------------------
    # Load configuration into table
    # --------------------------------------------------

    def load(self):

        header = self.page.table_instruments.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeToContents)
        header.setStretchLastSection(False)

        data = config_manager.instruments()

        self.page.spn_connection_timeout.setValue(
            data.get("connection_timeout", 10)
        )

        self.page.spn_measurement_timeout.setValue(
            data.get("measurement_timeout", 15)
        )

        self.page.spn_reconnect_timeout.setValue(
            data.get("reconnect_count", 3)
        )

        self.page.chk_instrument.setChecked(
            data.get("auto_connect_instruments", True)
        )

        table = self.page.table_instruments
        table.setRowCount(0)

        for row, item in enumerate(data.get("instruments", [])):

            table.insertRow(row)

            table.setItem(
                row, 0,
                QTableWidgetItem(item.get("instrument", ""))
            )

            table.setItem(
                row, 1,
                QTableWidgetItem(item.get("driver", ""))
            )

            table.setItem(
                row, 2,
                QTableWidgetItem(item.get("resource", ""))
            )

            table.setItem(
                row, 3,
                QTableWidgetItem(item.get("status", "Disconnected"))
            )

            table.setItem(
                row, 4,
                QTableWidgetItem(
                    str(bool(item.get("enabled", False)))
                )
            )

        try:
            instrument_manager.load_configuration()

        except Exception as exc:
            self.status.show(
                f"Instrument configuration warning: {exc}"
            )

    # --------------------------------------------------
    # Save configuration
    # --------------------------------------------------
    def save(self):
        try:
            table = self.page.table_instruments
            instruments = []

            valid_names = {"Digital Multimeter", "Power Supply", "Relay"}

            for row in range(table.rowCount()):
                name = table.item(row, 0).text().strip()
                if name not in valid_names:
                    continue

                instruments.append({
                    "instrument": name,
                    "driver": table.item(row, 1).text().strip(),
                    "resource": table.item(row, 2).text().strip(),
                    "status": table.item(row, 3).text().strip(),
                    "enabled": table.item(row, 4).text().strip().lower() == "true",
                })

            data = {
                "connection_timeout": self.page.spn_connection_timeout.value(),
                "measurement_timeout": self.page.spn_measurement_timeout.value(),
                "reconnect_count": self.page.spn_reconnect_timeout.value(),
                "auto_connect_instruments": self.page.chk_instrument.isChecked(),
                "instruments": instruments,
            }

            config_manager.save("instruments", data)
            instrument_manager.load_configuration()
            self.status.show("Instrument settings saved.")
            return True

        except Exception as error:
            MessageBox.warning(self.window, "Save Instrument Settings", str(error))
            return False



    # --------------------------------------------------
    # Selected row helper
    # --------------------------------------------------

    def selected_instrument(self):

        row = self.page.table_instruments.currentRow()

        if row < 0:
            return None

        item = self.page.table_instruments.item(row, 0)

        if item is None:
            return None

        return item.text().strip()

    # --------------------------------------------------
    # Connect selected instrument
    # --------------------------------------------------
    def connect_selected(self):
        if not self.save():
            return

        name = self.selected_instrument()
        if not name:
            MessageBox.warning(self.window, "Connect Instrument", "Select an instrument row first.")
            return

        result = instrument_manager.connect_instrument(name)
        self.refresh()

        if result is None:
            MessageBox.info(self.window, "Instrument Skipped", f"{name} is disabled -> Skipped (Ready).")
        elif result is True:
            MessageBox.info(self.window, "Connection Check PASS", f"{name}\n\n{instrument_manager.identify(name)}")
        else:
            MessageBox.warning(
                self.window,
                "Connection Check FAIL",
                f"{name}\n\n{instrument_manager.error(name) or instrument_manager.status(name)}",
            )


    # --------------------------------------------------
    # Connect all enabled instruments
    # --------------------------------------------------
    def connect_all(self):

        if not self.save():
            return

        try:

            results = instrument_manager.connect_all()

            self.refresh()

            passed = [
                name for name, result in results.items()
                if result is True
            ]

            failed = [
                name for name, result in results.items()
                if result is False
            ]

            skipped = [
                name for name, result in results.items()
                if result is None
            ]

            message = (
                f"Connection check completed.\n\n"
                f"Connected: {len(passed)}\n"
                f"Not Connected: {len(failed)}\n"
                f"Disabled: {len(skipped)}"
            )

            if passed:
                message += "\n\nConnected:\n" + "\n".join(passed)

            if failed:
                message += "\n\nNot Connected:\n" + "\n".join(failed)

            if skipped:
                message += "\n\nDisabled:\n" + "\n".join(skipped)

            MessageBox.info(
                self.window,
                "Instrument Connection Results",
                message,
            )

        except Exception as error:

            MessageBox.critical(
                self.window,
                "Instrument Connection Error",
                str(error),
            )


    # --------------------------------------------------
    # Refresh status column
    # --------------------------------------------------
    def refresh(self):

        table = self.page.table_instruments

        category_map = {
            "DMM": "DMM",
            "Power Supply": "Power Supply",
            "Relay": "Relay",
        }

        for row in range(table.rowCount()):

            display_name = table.item(row, 0).text().strip()

            manager_name = category_map.get(
                display_name,
                display_name,
            )

            status = instrument_manager.status(manager_name)

            table.setItem(
                row,
                3,
                QTableWidgetItem(status),
            )

        self.status.show("Instrument status refreshed.")


    # --------------------------------------------------
    # Identify selected
    # --------------------------------------------------

    def identify(self):

        name = self.selected_instrument()

        if not name:

            MessageBox.warning(
                self.window,
                "Identify",
                "Select an instrument row first.",
            )

            return

        identity = instrument_manager.identify(name)

        MessageBox.info(
            self.window,
            "Instrument Identity",
            identity,
        )

    # --------------------------------------------------
    # Test selected
    # --------------------------------------------------

    def test_selected(self):

        name = self.selected_instrument()

        if not name:

            MessageBox.warning(
                self.window,
                "Connection Test",
                "Select an instrument row first.",
            )

            return

        result = instrument_manager.self_test(name)

        self.refresh()

        if result:

            MessageBox.info(
                self.window,
                "Connection Test PASS",
                f"{name}\n\n"
                f"{instrument_manager.identify(name)}",
            )

        else:

            MessageBox.warning(
                self.window,
                "Connection Test FAIL",
                f"{name}\n\n"
                f"{instrument_manager.error(name) or 'No response'}",
            )
