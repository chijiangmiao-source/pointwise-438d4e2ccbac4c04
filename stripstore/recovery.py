from . import checkpoint
from .correction import Correction
from .samples import roll_bytes
from .snapshot import Snapshot


def open_roll(path, journal, initial):
    if not path.exists():
        if initial is None:
            raise FileNotFoundError('no commissioned roll')
        checkpoint.save(path, Snapshot(0, roll_bytes(initial)))
    point = checkpoint.load(path)
    for sequence, payload in journal.replay():
        if sequence <= point.revision:
            continue
        if sequence != point.revision + 1:
            raise ValueError('missing signed correction')
        point = Snapshot(sequence, Correction.decode(payload).apply(point.raw))
    return point
