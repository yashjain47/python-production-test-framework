from typing import List
from dataclasses import dataclass, field


@dataclass
class TestCase:

    name: str
    module: str = ""
    enabled: bool = True
    retry: int = 0
    timeout: int = 60
    exit_if_fail: bool = False
    mac_required: bool = False
    critical: bool = True
    delay_before: int = 0
    report: bool = True
    log_level: str = "INFO"
    instrument: list[str] = field(default_factory=list)
    parameters: dict = field(default_factory=dict)


@dataclass
class Stage:

    name: str
    enabled: bool = True
    stop_on_fail: bool = True
    tests: List[TestCase] = field(default_factory=list)