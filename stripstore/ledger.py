from threading import Lock
from . import checkpoint
from .correction import Correction
from .journal import Journal
from .recovery import open_roll
from .snapshot import Snapshot


class Ledger:
    def __init__(self, directory, initial):
        self.lock = Lock()
        self.base = directory / 'samples.base'
        self.journal = Journal(directory)
        self.head = open_roll(self.base, self.journal, initial)

    def view(self):
        with self.lock:
            return self.head

    def correct(self, first, values):
        change = Correction.capture(first, values)
        with self.lock:
            next_point = Snapshot(self.head.revision + 1, change.apply(self.head.raw))
            self.journal.append(next_point.revision, change.payload())
            self.head = next_point
            return next_point.revision

    def compact(self):
        with self.lock:
            checkpoint.save(self.base, self.head)
            self.journal.retire()
