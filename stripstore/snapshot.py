import struct
from dataclasses import dataclass
from .samples import WORD
from .selection import lower, validate


@dataclass(frozen=True)
class Snapshot:
    revision: int
    raw: bytes

    def sample(self, index):
        validate(index, index)
        return WORD.unpack_from(self.raw, index * WORD.size)[0]

    def median(self, lo, hi):
        validate(lo, hi)
        count = hi - lo + 1
        return lower(struct.unpack_from(f'<{count}H', self.raw, lo * WORD.size))
