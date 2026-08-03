from PyQt5.QtCore import QThread
from backend.workers.worker_manager import worker_manager


class ThreadManager:

    def __init__(self):
        self.threads = {}

    def start_worker(self, name, worker):

        if name in self.threads:
            return

        thread = QThread()
        worker.moveToThread(thread)

        worker_manager.register(name, worker)
        self.threads[name] = thread
        
        thread.started.connect(worker.run)
        worker.finished.connect(thread.quit)
        worker.finished.connect(worker.deleteLater)
        thread.finished.connect(thread.deleteLater)
        thread.finished.connect(lambda: self.cleanup(name))

        thread.start()

    def cleanup(self, name):
        self.threads.pop(name, None)
        worker_manager.remove(name)


thread_manager = ThreadManager()