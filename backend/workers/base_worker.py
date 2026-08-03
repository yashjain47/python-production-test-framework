from PyQt5.QtCore import QObject, pyqtSignal
from backend.workers.worker_status import WorkerStatus



class BaseWorker(QObject):

    finished = pyqtSignal()
    progress = pyqtSignal(int)
    error = pyqtSignal(str)
    log = pyqtSignal(str)
    status_changed = pyqtSignal(object)

    def __init__(self):
        super().__init__()
        self._running = True
        self.status = WorkerStatus.CREATED

    def set_status(self, status):
        self.status = status
        self.status_changed.emit(status)

    def stop(self):
        self._running = False
        self.set_status(WorkerStatus.STOPPING)