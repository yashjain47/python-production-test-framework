from __future__ import annotations

import logging
from pathlib import Path
from threading import RLock
from typing import Any


class SlotLogManager:
    """
    Manages per-DUT loggers.

    Each DUT receives a dedicated logger:

        Production.DUT.1
        Production.DUT.2
        Production.DUT.3

    This prevents parallel DUT executions from mixing
    their detailed log streams.
    """

    def __init__(
        self,
        log_directory: str | Path,
    ):
        self.log_directory = Path(
            log_directory
        )

        self.log_directory.mkdir(
            parents=True,
            exist_ok=True,
        )

        self._lock = RLock()

        self._loggers: dict[
            int,
            logging.Logger,
        ] = {}

    def get_logger(
        self,
        slot_id: int,
        serial: str = "",
    ) -> logging.Logger:

        slot_id = int(
            slot_id
        )

        with self._lock:

            if slot_id in self._loggers:
                return self._loggers[
                    slot_id
                ]

            logger_name = (
                f"Production.DUT."
                f"{slot_id}"
            )

            logger = logging.getLogger(
                logger_name
            )

            logger.setLevel(
                logging.DEBUG
            )

            logger.propagate = False

            safe_serial = (
                serial.strip()
                or f"DUT_{slot_id}"
            )

            log_file = (
                self.log_directory
                / f"{safe_serial}"
                f"_SLOT_{slot_id}.log"
            )

            if not logger.handlers:

                formatter = (
                    logging.Formatter(
                        "%(asctime)s | "
                        "%(levelname)-8s | "
                        "%(message)s"
                    )
                )

                handler = (
                    logging.FileHandler(
                        log_file,
                        encoding="utf-8",
                    )
                )

                handler.setFormatter(
                    formatter
                )

                logger.addHandler(
                    handler
                )

            self._loggers[
                slot_id
            ] = logger

            return logger

    def info(
        self,
        slot_id: int,
        message: str,
        serial: str = "",
    ) -> None:

        self.get_logger(
            slot_id,
            serial,
        ).info(
            message
        )

    def warning(
        self,
        slot_id: int,
        message: str,
        serial: str = "",
    ) -> None:

        self.get_logger(
            slot_id,
            serial,
        ).warning(
            message
        )

    def error(
        self,
        slot_id: int,
        message: str,
        serial: str = "",
    ) -> None:

        self.get_logger(
            slot_id,
            serial,
        ).error(
            message
        )

    def debug(
        self,
        slot_id: int,
        message: str,
        serial: str = "",
    ) -> None:

        self.get_logger(
            slot_id,
            serial,
        ).debug(
            message
        )

    def close_slot(
        self,
        slot_id: int,
    ) -> None:

        slot_id = int(
            slot_id
        )

        with self._lock:

            logger = self._loggers.pop(
                slot_id,
                None,
            )

            if logger is None:
                return

            for handler in logger.handlers:

                handler.flush()

                handler.close()

                logger.removeHandler(
                    handler
                )

    def close_all(
        self,
    ) -> None:

        with self._lock:

            slot_ids = list(
                self._loggers.keys()
            )

        for slot_id in slot_ids:

            self.close_slot(
                slot_id
            )