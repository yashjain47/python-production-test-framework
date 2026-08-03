class WorkerManager:

    def __init__(self):
        self.workers = {}

    def register(self, name, worker):
        self.workers[name] = worker

    def get(self, name):
        return self.workers.get(name)

    def remove(self, name):
        self.workers.pop(name, None)

    def stop(self, name):
        worker = self.get(name)
        if worker:
            worker.stop()

    def stop_all(self):
        for worker in self.workers.values():
            worker.stop()


worker_manager = WorkerManager()