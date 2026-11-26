from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from threading import RLock
from typing import Any

from backend.managers.dut_manager import DUTManager
from backend.models.station import Station
from backend.station.execution_mode import ExecutionMode


class StationManager:
    DEFAULT_CONFIG_CANDIDATES = (
        Path("config/station.json"),
        Path("Config/station.json"),
        Path("configs/station.json"),
    )

    def __init__(
        self,
        config_path: str | Path | None = None,
        config_data: dict[str, Any] | None = None,
    ):
        self._lock = RLock()
        self._config_path = (
            Path(config_path)
            if config_path is not None
            else self._find_default_config()
        )

        self._raw_config: dict[str, Any] = {}

        if config_data is not None:
            self._raw_config = dict(config_data)
        elif self._config_path is not None:
            self._raw_config = self._read_json(self._config_path)

        self._validate_config(self._raw_config)

        self.station = Station.from_config(self._raw_config)
        self.dut_manager = DUTManager(self.station)

    @property
    def config_path(self) -> Path | None:
        return self._config_path

    @property
    def execution_mode(self) -> ExecutionMode:
        return self.station.execution_mode

    @property
    def dut_count(self) -> int:
        return self.station.dut_count

    def get_station(self) -> Station:
        return self.station

    def reload(self) -> Station:
        with self._lock:
            if self._config_path is None:
                raise FileNotFoundError(
                    "Station configuration path is not available."
                )

            if self.dut_manager.running():
                raise RuntimeError(
                    "Station configuration cannot be reloaded "
                    "while execution is running."
                )

            config = self._read_json(self._config_path)
            self._validate_config(config)

            self._raw_config = config
            self.station = Station.from_config(config)
            self.dut_manager = DUTManager(self.station)

            return self.station

    def update_execution_mode(
        self,
        mode: str | ExecutionMode,
        *,
        save: bool = True,
    ) -> ExecutionMode:
        normalized = ExecutionMode.from_value(mode)

        with self._lock:
            if self.dut_manager.running():
                raise RuntimeError(
                    "Execution mode cannot be changed while tests are running."
                )

            self.station.execution_mode = normalized
            self._raw_config["execution_mode"] = normalized.value

            if save:
                self.save()

        return normalized

    def update_dut_count(
        self,
        dut_count: int,
        *,
        save: bool = True,
    ) -> int:
        dut_count = int(dut_count)

        with self._lock:
            self.dut_manager.configure_slots(dut_count)
            self._raw_config["dut_count"] = dut_count

            if save:
                self.save()

        return dut_count

    def record_result(
        self,
        result: str,
        *,
        save: bool = True,
    ) -> None:
        with self._lock:
            self.station.record_result(result)

            self._raw_config.update(
                self.station.statistics_payload()
            )

            if save:
                self.save()

    def save(self) -> None:
        with self._lock:
            if self._config_path is None:
                raise FileNotFoundError(
                    "Station configuration path is not available."
                )

            payload = self.to_dict()
            self._atomic_write_json(
                self._config_path,
                payload,
            )

            self._raw_config = dict(payload)

    def to_dict(self) -> dict[str, Any]:
        with self._lock:
            payload = dict(self._raw_config)

            payload.update(
                {
                    "station_id": self.station.station_id,
                    "station_name": self.station.station_name,
                    "line_name": self.station.line_name,
                    "execution_mode": (
                        self.station.execution_mode.value
                    ),
                    "dut_count": self.station.dut_count,
                    "target_cycle_time": (
                        self.station.target_cycle_time
                    ),
                    "operator_login_required": (
                        self.station.operator_login_required
                    ),
                    "allow_offline_mode": (
                        self.station.allow_offline_mode
                    ),
                }
            )

            payload.update(
                self.station.statistics_payload()
            )

            return payload

    @classmethod
    def _find_default_config(cls) -> Path | None:
        environment_path = os.getenv("STATION_CONFIG_PATH")

        if environment_path:
            path = Path(environment_path)

            if path.exists():
                return path

        for candidate in cls.DEFAULT_CONFIG_CANDIDATES:
            if candidate.exists():
                return candidate

        return cls.DEFAULT_CONFIG_CANDIDATES[0]

    @staticmethod
    def _read_json(path: Path) -> dict[str, Any]:
        if not path.exists():
            raise FileNotFoundError(
                f"Station configuration not found: {path}"
            )

        try:
            with path.open(
                "r",
                encoding="utf-8",
            ) as file:
                data = json.load(file)
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"Invalid JSON in station configuration: {path}"
            ) from exc

        if not isinstance(data, dict):
            raise ValueError(
                "Station configuration root must be a JSON object."
            )

        return data

    @staticmethod
    def _validate_config(
        config: dict[str, Any],
    ) -> None:
        dut_count = int(config.get("dut_count", 1))

        if not 1 <= dut_count <= 10:
            raise ValueError(
                "station.json: dut_count must be between 1 and 10."
            )

        ExecutionMode.from_value(
            config.get("execution_mode", "SERIES")
        )

        target_cycle_time = int(
            config.get("target_cycle_time", 45)
        )

        if target_cycle_time < 0:
            raise ValueError(
                "station.json: target_cycle_time cannot be negative."
            )

    @staticmethod
    def _atomic_write_json(
        path: Path,
        payload: dict[str, Any],
    ) -> None:
        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        temporary_path: str | None = None

        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=str(path.parent),
                prefix=f".{path.name}.",
                suffix=".tmp",
                delete=False,
            ) as temporary_file:
                json.dump(
                    payload,
                    temporary_file,
                    indent=4,
                    ensure_ascii=False,
                )

                temporary_file.write("\n")
                temporary_file.flush()
                os.fsync(temporary_file.fileno())

                temporary_path = temporary_file.name

            os.replace(
                temporary_path,
                path,
            )

        finally:
            if (
                temporary_path is not None
                and os.path.exists(temporary_path)
            ):
                os.remove(temporary_path)
