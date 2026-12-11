import os
from .samples import CAPACITY, SECTOR


class ReadWindow:
    def __init__(self, stream):
        self.stream = stream
        self.size = os.fstat(stream.fileno()).st_size
        if not 0 < self.size <= CAPACITY or self.size % SECTOR:
            raise IOError('card outside device geometry')
        self.trace = []

    def read(self, sector):
        if len(self.trace) >= 12:
            raise IOError('field read window exhausted')
        if not 0 <= sector < self.size // SECTOR:
            raise IOError('sector outside card')
        self.trace.append(sector)
        self.stream.seek(sector * SECTOR)
        data = self.stream.read(SECTOR)
        if len(data) != SECTOR:
            raise IOError('short device read')
        return data
