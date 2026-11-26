from __future__ import annotations
from enum import Enum


class ExecutionMode(
    str,
    Enum,
):

    SERIES = "SERIES"
    PARALLEL = "PARALLEL"

    @classmethod
    def from_value(
        cls,
        value: object,
    ) -> "ExecutionMode":

        if isinstance(
            value,
            cls,
        ):

            return value

        normalized = str(
            value
            or cls.SERIES.value
        ).strip().upper()

        aliases = {

            "SEQUENTIAL":
                cls.SERIES,

            "SEQUENCE":
                cls.SERIES,

            "SERIAL":
                cls.SERIES,

            "PAR":
                cls.PARALLEL,

        }

        if normalized in aliases:

            return aliases[
                normalized
            ]

        try:

            return cls(
                normalized
            )

        except ValueError as error:

            allowed = ", ".join(
                mode.value
                for mode in cls
            )

            raise ValueError(
                f"Invalid execution mode "
                f"'{value}'. "
                f"Allowed values: "
                f"{allowed}."
            ) from error