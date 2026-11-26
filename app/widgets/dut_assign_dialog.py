from __future__ import annotations

from PyQt5.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QVBoxLayout,
)

from app.messagebox import (
    MessageBox,
)


class DutAssignDialog(QDialog):
    """
    Assigns a DUT serial/model/batch to a station slot.
    """

    def __init__(
        self,
        slot_id: int,
        parent=None,
        existing=None,
    ):

        super().__init__(
            parent
        )

        self.slot_id = int(
            slot_id
        )

        existing = existing or {}

        self.setWindowTitle(
            f"Assign DUT {self.slot_id}"
        )

        self.resize(
            420,
            220,
        )

        layout = QVBoxLayout(
            self
        )

        form = QFormLayout()

        self.txt_serial = (
            QLineEdit()
        )

        self.txt_model = (
            QLineEdit()
        )

        self.txt_batch = (
            QLineEdit()
        )

        self.txt_mac = (
            QLineEdit()
        )

        self.txt_serial.setText(
            existing.get(
                "serial",
                "",
            )
        )

        self.txt_model.setText(
            existing.get(
                "model",
                "",
            )
        )

        self.txt_batch.setText(
            existing.get(
                "batch",
                "",
            )
        )

        self.txt_mac.setText(
            existing.get(
                "mac",
                "",
            )
        )

        form.addRow(
            "Serial Number:",
            self.txt_serial,
        )

        form.addRow(
            "Model:",
            self.txt_model,
        )

        form.addRow(
            "Batch:",
            self.txt_batch,
        )

        form.addRow(
            "MAC:",
            self.txt_mac,
        )

        layout.addLayout(
            form
        )

        self.buttons = (
            QDialogButtonBox(
                QDialogButtonBox.Ok
                | QDialogButtonBox.Cancel
            )
        )

        self.buttons.accepted.connect(
            self.accept_dialog
        )

        self.buttons.rejected.connect(
            self.reject
        )

        layout.addWidget(
            self.buttons
        )

    def accept_dialog(
        self,
    ) -> None:

        if not self.txt_serial.text().strip():

            MessageBox.warning(
                self,
                "DUT",
                "Serial Number is required.",
            )

            self.txt_serial.setFocus()

            return

        self.accept()

    def get_data(
        self,
    ) -> dict:

        return {
            "serial":
                self.txt_serial
                .text()
                .strip(),

            "model":
                self.txt_model
                .text()
                .strip(),

            "batch":
                self.txt_batch
                .text()
                .strip(),

            "mac":
                self.txt_mac
                .text()
                .strip(),
        }