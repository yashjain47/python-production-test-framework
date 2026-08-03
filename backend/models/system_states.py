from enum import Enum


class SystemState(str, Enum):

    UNUSED = "-"
    CHECKING = "Checking"
    CONNECTED = "Connected"
    DISCONNECTED = "Disconnected"