from __future__ import annotations

from typing import Any, Iterable

from PyQt5.QtCore import QObject

from app.messagebox import MessageBox
from app.pages.dut.dut_dashboard_page import DutDashboardPage
from backend.logging.logger import log_error, log_info
from backend.station.station_manager import StationManager
from communication.signals import signals


class StationUIController(QObject):
    """
    Connects the StationManager backend with the UI.

    Behavior:
        DUT count = 1
            -> existing single-DUT UI can remain active

        DUT count > 1
            -> multi-DUT dashboard is used

    The controller itself does not execute tests directly.
    It delegates all execution operations to StationManager.
    """

    def __init__(
        self,
        window: Any,
        station_manager: StationManager,
        single_dut_page: Any = None,
        multi_dut_container: Any = None,
    ):
        super().__init__(window)

        self.window = window
        self.station_manager = station_manager

        self.single_dut_page = single_dut_page
        self.multi_dut_container = (
            multi_dut_container
        )

        self.dashboard: (
            DutDashboardPage | None
        ) = None

        self._connect_signals()
        self._configure_ui_mode()

    # ---------------------------------------------------------
    # Signals
    # ---------------------------------------------------------

    def _connect_signals(self) -> None:

        signals.dut_updated.connect(
            self._on_dut_updated
        )

        signals.dut_reset.connect(
            self._on_dut_reset
        )

        signals.engine_finished.connect(
            self._on_engine_finished
        )

        signals.todays_data.connect(
            self._on_statistics_changed
        )

    # ---------------------------------------------------------
    # UI mode
    # ---------------------------------------------------------

    @property
    def is_multi_dut(self) -> bool:

        return (
            self.station_manager.dut_count > 1
        )

    def _configure_ui_mode(self) -> None:

        if self.is_multi_dut:

            self._show_multi_dut_mode()

        else:

            self._show_single_dut_mode()

    def _show_single_dut_mode(self) -> None:

        if self.single_dut_page is not None:

            self.single_dut_page.setVisible(
                True
            )

        if self.multi_dut_container is not None:

            self.multi_dut_container.setVisible(
                False
            )

    def _show_multi_dut_mode(self) -> None:

        if self.single_dut_page is not None:

            self.single_dut_page.setVisible(
                False
            )

        if self.multi_dut_container is not None:

            self.multi_dut_container.setVisible(
                True
            )

        self._ensure_multi_dut_dashboard()

    def _ensure_multi_dut_dashboard(self) -> None:

        if self.multi_dut_container is None:

            return

        if self.dashboard is not None:

            return

        self.dashboard = (
            DutDashboardPage(
                station_manager=(
                    self.station_manager
                ),
                parent=(
                    self.multi_dut_container
                ),
            )
        )

        layout = (
            self.multi_dut_container
            .layout()
        )

        if layout is None:

            from PyQt5.QtWidgets import (
                QVBoxLayout,
            )

            layout = QVBoxLayout(
                self.multi_dut_container
            )

        layout.addWidget(
            self.dashboard
        )

    # ---------------------------------------------------------
    # Configuration reload
    # ---------------------------------------------------------

    def reload_station_configuration(
        self,
    ) -> None:

        try:

            self.station_manager.reload_configuration()

            self.dashboard = None

            self._configure_ui_mode()

            log_info(
                "Station configuration reloaded."
            )

        except Exception as error:

            log_error(
                "Failed to reload station "
                f"configuration: {error}"
            )

            MessageBox.error(
                self.window,
                "Station Configuration",
                str(error),
            )

    # ---------------------------------------------------------
    # DUT operations
    # ---------------------------------------------------------

    def assign_dut(
        self,
        slot_id: int,
        serial: str,
        model: str = "",
        batch: str = "",
        mac: str = "",
    ) -> None:

        try:

            self.station_manager.set_dut_identity(
                slot_id=slot_id,
                serial=serial,
                model=model,
                batch=batch,
                mac=mac,
            )

        except Exception as error:

            log_error(
                f"Failed to assign DUT "
                f"{slot_id}: {error}"
            )

            MessageBox.error(
                self.window,
                "DUT Assignment",
                str(error),
            )

    def reset_dut(
        self,
        slot_id: int,
    ) -> None:

        try:

            self.station_manager.reset_slots(
                [slot_id]
            )

        except Exception as error:

            log_error(
                f"Failed to reset DUT "
                f"{slot_id}: {error}"
            )

            MessageBox.error(
                self.window,
                "DUT Reset",
                str(error),
            )

    # ---------------------------------------------------------
    # Execution operations
    # ---------------------------------------------------------

    def start_ready_duts(
        self,
    ) -> None:

        ready = (
            self.station_manager
            .dut_manager
            .ready()
        )

        slot_ids = [
            dut.slot_id
            for dut in ready
        ]

        if not slot_ids:

            MessageBox.warning(
                self.window,
                "Start Test",
                "No DUT is ready.",
            )

            return

        self.start_slots(
            slot_ids
        )

    def start_slots(
        self,
        slot_ids: Iterable[int],
    ) -> None:

        normalized_slots = [
            int(slot_id)
            for slot_id in slot_ids
        ]

        if not normalized_slots:

            return

        try:

            self.station_manager.start_slots(
                normalized_slots
            )

        except Exception as error:

            log_error(
                f"Failed to start DUT slots "
                f"{normalized_slots}: {error}"
            )

            MessageBox.error(
                self.window,
                "Execution Error",
                str(error),
            )

    def pause_slots(
        self,
        slot_ids: Iterable[int] | None = None,
    ) -> None:

        self.station_manager.pause_slots(
            slot_ids
        )

    def resume_slots(
        self,
        slot_ids: Iterable[int] | None = None,
    ) -> None:

        self.station_manager.resume_slots(
            slot_ids
        )

    def stop_slots(
        self,
        slot_ids: Iterable[int] | None = None,
    ) -> None:

        self.station_manager.stop_slots(
            slot_ids
        )

    def abort_slots(
        self,
        slot_ids: Iterable[int] | None = None,
    ) -> None:

        self.station_manager.abort_slots(
            slot_ids
        )

    # ---------------------------------------------------------
    # Signal handlers
    # ---------------------------------------------------------

    def _on_dut_updated(
        self,
        payload: Any,
    ) -> None:

        if self.dashboard is not None:

            self.dashboard.refresh()

    def _on_dut_reset(
        self,
        payload: Any,
    ) -> None:

        if self.dashboard is not None:

            self.dashboard.refresh()

    def _on_engine_finished(
        self,
        payload: Any,
    ) -> None:

        if self.dashboard is not None:

            self.dashboard.refresh()

    def _on_statistics_changed(
        self,
    ) -> None:

        if self.dashboard is not None:

            self.dashboard.refresh()


