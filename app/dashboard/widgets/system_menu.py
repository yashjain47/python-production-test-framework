from PyQt5.QtWidgets import (
    QWidget,
    QWidgetAction,
    QLabel,
    QGridLayout,
    QMenu,
)

from communication.signals import signals
from backend.models.instruments import InstrumentType
from backend.models.system_states import SystemState
from backend.startup.system_status_manager import system_status_manager

class SystemMenu(QMenu):

    def __init__(self):

        super().__init__()

        self.labels = {}
        widget = QWidget()
        layout = QGridLayout(widget)
        systems = [

            InstrumentType.DMM.value,
            InstrumentType.PSU.value,
            InstrumentType.RELAY.value,
            InstrumentType.MES.value,
        ]

        for row, name in enumerate(systems):

            title = QLabel(name)
            status = QLabel("-")
            layout.addWidget(title, row, 0)
            layout.addWidget(status, row, 1)
            self.labels[name] = status

        action = QWidgetAction(self)
        action.setDefaultWidget(widget)
        self.addAction(action)
        signals.system_status_changed.connect(self.update_status)

        # load current state
        self.update_status(system_status_manager.status)



    # ---------------------------------------------

    def update_status(self, status):

        for instrument, state in status.items():

            if instrument not in self.labels:
                continue

            label = self.labels[instrument]

            if state == SystemState.UNUSED:

                label.setText("-")
                label.setStyleSheet("""
                    color:gray;
                    font-weight:bold;
                """)

            elif state == SystemState.CHECKING:

                label.setText("🟠 Checking")
                label.setStyleSheet("""
                    color:#F9A825;
                    font-weight:bold;
                """)

            elif state == SystemState.CONNECTED:

                label.setText("🟢 Connected")
                label.setStyleSheet("""
                    color:#2E7D32;
                    font-weight:bold;
                """)

            else:

                label.setText("🔴 Disconnected")
                label.setStyleSheet("""
                    color:#D32F2F;
                    font-weight:bold;
                """)