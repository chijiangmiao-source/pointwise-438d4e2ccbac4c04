import os
from threading import Lock
from .cardwriter import CardWriter
from .durable import sync_directory
from .packer import build


class Shelf:
    def __init__(self, directory):
        self.directory = directory
        self.visible = directory / 'issued.card'
        self.staging = directory / 'press.part'
        self.lock = Lock()
        self.staging.unlink(missing_ok=True)

    def issue(self, ledger, hook):
        with self.lock:
            point = ledger.view()
            with self.staging.open('wb') as output:
                build(point, CardWriter(output, hook))
                output.flush()
                os.fsync(output.fileno())
            os.replace(self.staging, self.visible)
            sync_directory(self.directory)
            hook('durable')
            ledger.compact()
            return point.revision
