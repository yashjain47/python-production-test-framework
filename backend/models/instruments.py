from enum import Enum


class InstrumentType(str, Enum):

    DMM = "DMM"
    PSU = "Power Supply"
    RELAY = "Relay"
    MES = "Server"