import struct
from dataclasses import dataclass
from .samples import POINTS, encode

START = struct.Struct('<I')


@dataclass(frozen=True)
class Correction:
    first: int
    data: bytes

    def __post_init__(self):
        count, odd = divmod(len(self.data), 2)
        if odd or not count or self.first < 0 or self.first + count > POINTS:
            raise ValueError('invalid correction extent')

    @classmethod
    def capture(cls, first, values):
        return cls(first, encode(values))

    @classmethod
    def decode(cls, payload):
        return cls(START.unpack_from(payload)[0], payload[START.size:])

    def payload(self):
        return START.pack(self.first) + self.data

    def apply(self, raw):
        start = self.first * 2
        return raw[:start] + self.data + raw[start + len(self.data):]
