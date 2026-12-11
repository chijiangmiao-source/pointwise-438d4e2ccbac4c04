from .samples import PAGE, SECTOR
from .selection import lower


def build(snapshot, card):
    card.write(b'STRIP1'.ljust(SECTOR, b'\0'))
    representatives = []
    for offset in range(0, len(snapshot.raw), SECTOR):
        representatives.append(lower(PAGE.unpack_from(snapshot.raw, offset)))
    card.write(PAGE.pack(*representatives))
    card.write(snapshot.raw)
