from dataclasses import dataclass


@dataclass
class OperatorContext:
    id: str = ""
    name: str = ""


@dataclass
class DUTContext:
    serial: str = ""
    model: str = ""
    batch: str = ""


@dataclass
class StationContext:
    station_id: str = ""
    station_name: str = ""