import os
from .durable import replace_bytes, sync_directory
from .framing import frame, read_frame


class Journal:
    def __init__(self, directory):
        self.path = directory / 'corrections.wal'
        if not self.path.exists():
            replace_bytes(self.path, b'')

    def replay(self):
        with self.path.open('r+b') as stream:
            while True:
                start = stream.tell()
                item = read_frame(stream)
                if item is None:
                    if stream.tell() != start:
                        stream.truncate(start)
                        stream.flush()
                        os.fsync(stream.fileno())
                    return
                yield item

    def append(self, sequence, payload):
        with self.path.open('ab') as stream:
            stream.write(frame(sequence, payload))
            stream.flush()
            os.fsync(stream.fileno())

    def retire(self):
        replace_bytes(self.path, b'')
