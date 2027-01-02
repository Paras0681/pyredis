import threading

class Database:
    def __init__(self):
        self.data = {}
        self.lock = threading.RLock()

    def set(self, key, value):
        with self.lock:
            self.data[key] = value

    def get(self, key):
        with self.lock:
            return self.data.get(key)

    def delete(self, keys):
        with self.lock:
            deleted = 0
            for key in keys:
                if key in self.data:
                    del self.data[key]
                    deleted+=1
            return deleted

    def exists(self, keys):
        existing = 0
        with self.lock:
            for key in keys:
                if key in self.data:
                    existing+=1
            return existing