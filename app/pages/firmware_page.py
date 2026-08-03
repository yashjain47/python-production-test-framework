from PyQt5.QtWidgets import (QFileDialog, QHeaderView, QTableWidgetItem)
from backend.config.config_manager import config_manager


class FirmwareController:

    def __init__(self, page, window):

        self.page = page
        self.window = window
        self.status = window.status

        self.load()

        self.page.btn_browse.clicked.connect(self.import_firmware)

        

    def load(self):

        table = self.page.table_firmware
        table.setRowCount(0)

        header = self.page.table_firmware.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeToContents)
        header.setStretchLastSection(False)

        firmware = config_manager.firmware()

        if firmware is None:
            return

        for row, item in enumerate(firmware):

            table.insertRow(row)

            table.setItem(row,0,QTableWidgetItem(item["test_name"]))
            table.setItem(row,1,QTableWidgetItem(item["firmware_name"]))
            table.setItem(row,2,QTableWidgetItem(item["version"]))
            table.setItem(row,3,QTableWidgetItem(item["location"]))
            table.setItem(row,4,QTableWidgetItem(item["programmer"]))
            table.setItem(row,5,QTableWidgetItem(item["arguments"]))
            table.setItem(row,6,QTableWidgetItem(str(item["enabled"])))

        self.status.show("Changes discarded.")



    def save(self):
            
        try:

            table = self.page.table_firmware

            firmware = []

            for row in range(table.rowCount()):

                firmware.append({
                    "test_name":table.item(row,0).text(),
                    "firmware_name":table.item(row,1).text(),
                    "version":table.item(row,2).text(),
                    "location":table.item(row,3).text(),
                    "programmer":table.item(row,4).text(),
                    "arguments":table.item(row,5).text(),
                    "enabled":table.item(row,6).text()=="True"
                })

            config_manager.save("firmware", firmware)
            self.status.show("✔ Firmware configuration saved.")

        except Exception as e:
            self.status.show("X Firmware Settings not updated.")



    def restore_defaults(self):

        self.page.table_firmware.setRowCount(0)
        self.status.show("Firmware table cleared.")


    def import_firmware(self):

        filename, _ = QFileDialog.getOpenFileName(
            self.window,
            "Select Firmware",
            "",
            "Firmware (*.hex *.bin *.elf *.srec)"
        )

        if not filename:
            return

        table = self.page.table_firmware
        row = table.rowCount()
        table.insertRow(row)

        table.setItem(row,0,QTableWidgetItem("SFT Test"))
        table.setItem(row,1,QTableWidgetItem(filename.split("/")[-1]))
        table.setItem(row,2,QTableWidgetItem("1.0.0"))
        table.setItem(row,3,QTableWidgetItem(filename))
        table.setItem(row,4,QTableWidgetItem("STM32CubeProgrammer"))
        table.setItem(row,5,QTableWidgetItem("-w -v"))
        table.setItem(row,6,QTableWidgetItem("True"))

        self.status.show("Firmware added.")