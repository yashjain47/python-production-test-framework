from PyQt5.QtWidgets import (QMenu,QWidgetAction, QLabel, QWidget, QGridLayout)


class StationMenu(QMenu):

    def __init__(self, station):

        super().__init__()
        self.setStyleSheet("""

            QMenu{

            background:white;
            border:1px solid #C8C8C8;

            }

            QLabel{
            font:10pt "Segoe UI";
            padding:4px;
            }
        """)

        widget = QWidget()
        layout = QGridLayout(widget)


        # STATION ID 
        layout.addWidget(QLabel("Station ID"),0,0)
        id_label = QLabel(station["station_id"])
        id_label.setStyleSheet("""
        font:11pt;
        font-weight:bold;
        color:#1565C0;
        """)

        layout.addWidget(id_label,0,1)



        # STATION NAME
        layout.addWidget(QLabel("Station Name"),1,0)
        id_label2 = QLabel(station["station_name"])
        id_label2.setStyleSheet("""
        font:11pt;
        font-weight:bold;
        color:#1565C0;
        """)

        layout.addWidget(id_label2,1,1)

        
        action = QWidgetAction(self)
        action.setDefaultWidget(widget)
        self.addAction(action)