import os
from pathlib import Path
from shutil import copyfileobj
from tempfile import NamedTemporaryFile
from .durable import sync_directory
from .samples import CAPACITY, SECTOR


def collect(source, destination):
    destination = Path(destination)
    with source.open('rb') as issued:
        size = os.fstat(issued.fileno()).st_size
        if not 0 < size <= CAPACITY or size % SECTOR:
            raise ValueError('unreadable issue')
        with NamedTemporaryFile(dir=destination.parent, delete=False) as out:
            temporary = Path(out.name)
            try:
                copyfileobj(issued, out)
                out.flush()
                os.fsync(out.fileno())
            except BaseException:
                temporary.unlink(missing_ok=True)
                raise
    try:
        os.replace(temporary, destination)
        sync_directory(destination.parent)
    finally:
        temporary.unlink(missing_ok=True)
