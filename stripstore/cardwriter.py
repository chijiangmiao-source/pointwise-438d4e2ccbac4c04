import os
from .samples import CAPACITY, SECTOR


class CardWriter:
    def __init__(self, stream, hook):
        self.stream = stream
        self.hook = hook
        self.size = 0

    def write(self, data):
        if not data or len(data) % SECTOR or self.size + len(data) > CAPACITY:
            raise ValueError('invalid card extent')
        if self.size == 0:
            half = SECTOR // 2
            self.stream.write(data[:half])
            self.stream.flush()
            os.fsync(self.stream.fileno())
            self.hook('half')
            data = memoryview(data)[half:]
            self.size += half
        self.stream.write(data)
        self.size += len(data)
