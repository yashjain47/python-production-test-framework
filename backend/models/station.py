from dataclasses import dataclass, field

from backend.models.dut import DUT


@dataclass
class Station:
    """
    Represents one Production Station.

    One station can have multiple DUT slots.

    Example:

        Station 1

            DUT1

            DUT2

            DUT3

            DUT4
    """

    station_id: str = ""
    station_name: str = ""
    line_name: str = ""
    execution_mode: str = "SERIES"
    dut_count: int = 1
    target_cycle_time: int = 45
    operator_login_required: bool = True
    allow_offline_mode: bool = False
    total: int = 0
    passed: int = 0
    failed: int = 0
    yield_percent: float = 0.0
    duts: list[DUT] = field(default_factory=list)

    # -------------------------------------------------

    def create_duts(self):

        self.duts.clear()

        for slot in range(1, self.dut_count + 1):
            self.duts.append(DUT(slot=slot))

    # -------------------------------------------------

    def get_dut(self, slot: int):

        for dut in self.duts:

            if dut.slot == slot:
                return dut

        return None

    # -------------------------------------------------

    def reset_statistics(self):

        self.total = 0
        self.passed = 0
        self.failed = 0
        self.yield_percent = 0.0

    # -------------------------------------------------

    def update_statistics(self):

        self.total = self.passed + self.failed

        if self.total == 0:
            self.yield_percent = 0.0
        else:
            self.yield_percent = round((self.passed / self.total) * 100, 2)

    # -------------------------------------------------

    def reset_all_duts(self):

        for dut in self.duts:
            dut.reset()
