from __future__ import annotations

import traceback
from typing import Iterable

from backend.logging.logger import (
    get_logger,
    log,
)

from backend.station.station_manager import (
    StationManager,
)

from backend.workers.base_worker import (
    BaseWorker,
)

from backend.workers.worker_status import (
    WorkerStatus,
)


logger = get_logger(__name__)


class TestWorker(BaseWorker):
    """
    Executes production testing for one or more DUT slots.

    Series / Parallel execution is decided by StationManager
    and the configured station execution_mode.
    """

    def __init__(
        self,
        station_manager: StationManager,
        slot_ids: Iterable[int] | None = None,
    ):

        super().__init__()

        self.station_manager = (
            station_manager
        )

        self.slot_ids = (

            [
                int(slot_id)
                for slot_id
                in slot_ids
            ]

            if slot_ids is not None

            else None
        )

    # ---------------------------------------------------------
    # Run
    # ---------------------------------------------------------

    def run(
        self,
    ) -> None:

        logger.info(
            "Test Worker Started"
        )

        self.set_status(
            WorkerStatus.STARTING
        )

        try:

            self.mark_running()

            results = (
                self.station_manager
                .start_slots(
                    self.slot_ids
                )
            )

            self.mark_finished(
                results
            )

        except ModuleNotFoundError as error:

            message = (
                "MODULE NOT FOUND : "
                f"{error.name or str(error)}"
            )

            logger.exception(
                message
            )

            log(
                "ERROR",
                message,
            )

            self.mark_error(
                error
            )

        except Exception as error:

            logger.exception(
                "Production test worker failed."
            )

            traceback.print_exc()

            log(
                "ERROR",
                f"Test Worker Error : {error}",
            )

            self.mark_error(
                error
            )

        finally:

            logger.info(
                "Test Worker Finished"
            )

    # ---------------------------------------------------------
    # Controls
    # ---------------------------------------------------------

    def stop(
        self,
    ) -> None:

        super().stop()

        self.station_manager.stop_slots(
            self.slot_ids
        )

    def abort(
        self,
    ) -> None:

        super().stop()

        self.station_manager.abort_slots(
            self.slot_ids
        )

    def pause(
        self,
    ) -> None:

        self.station_manager.pause_slots(
            self.slot_ids
        )

    def resume(
        self,
    ) -> None:

        self.station_manager.resume_slots(
            self.slot_ids
        )