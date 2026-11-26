from __future__ import annotations

from threading import RLock
from typing import Any

from PyQt5.QtCore import QObject, pyqtSignal

from backend.workers.worker_status import WorkerStatus


class BaseWorker(QObject):
    """
    Base worker used by QThread.

    The worker itself does not create or manage QThread.
    ThreadManager owns the QThread lifecycle.
    """

    finished = pyqtSignal()
    completed = pyqtSignal(object)

    progress = pyqtSignal(object)
    error = pyqtSignal(str)
    log = pyqtSignal(str)

    status_changed = pyqtSignal(object)

    def __init__(self):

        super().__init__()

        self._lock = RLock()

        self._running = False
        self._stop_requested = False

        self.status = WorkerStatus.CREATED

    # ---------------------------------------------------------
    # Properties
    # ---------------------------------------------------------

    @property
    def running(self) -> bool:

        with self._lock:
            return self._running

    @property
    def stop_requested(self) -> bool:

        with self._lock:
            return self._stop_requested

    # ---------------------------------------------------------
    # Status
    # ---------------------------------------------------------

    def set_status(
        self,
        status: WorkerStatus,
    ) -> None:

        with self._lock:

            self.status = status

        self.status_changed.emit(
            status
        )

    # ---------------------------------------------------------
    # Lifecycle
    # ---------------------------------------------------------

    def mark_running(self) -> None:

        with self._lock:

            self._running = True

            self._stop_requested = False

        self.set_status(
            WorkerStatus.RUNNING
        )

    def mark_finished(
        self,
        result: Any = None,
    ) -> None:

        with self._lock:

            self._running = False

        self.set_status(
            WorkerStatus.FINISHED
        )

        self.completed.emit(
            result
        )

        self.finished.emit()

    def mark_error(
        self,
        error: Exception | str,
    ) -> None:

        with self._lock:

            self._running = False

        self.set_status(
            WorkerStatus.ERROR
        )

        self.error.emit(
            str(error)
        )

    # ---------------------------------------------------------
    # Stop
    # ---------------------------------------------------------

    def stop(self) -> None:

        with self._lock:

            self._stop_requested = True

        self.set_status(
            WorkerStatus.STOPPING
        )