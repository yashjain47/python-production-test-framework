
from enum import Enum


class InstrumentStatus(str, Enum):
    DISABLED = "Disabled"
    NOT_CONFIGURED = "Not Configured"
    DISCONNECTED = "Disconnected"
    CONNECTING = "Connecting"
    CONNECTED = "Connected"
    UNAVAILABLE = "Unavailable"
    ERROR = "Error"
