from dataclasses import dataclass


@dataclass
class CheckResult:

    name: str
    status: bool
    message: str