from .samples import PAGE
from .selection import lower, validate


def measure(read, lo, hi):
    validate(lo, hi)
    if read(0)[:6] != b'STRIP1':
        raise ValueError('unknown card type')
    first, last = lo // 256, hi // 256
    if last - first < 10:
        values = []
        for page in range(first, last + 1):
            values.extend(PAGE.unpack(read(2 + page)))
        start = lo - first * 256
        return lower(values[start:start + hi - lo + 1])
    representatives = PAGE.unpack(read(1))
    return lower(representatives[first:last + 1])
