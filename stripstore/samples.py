import struct

POINTS = 65536
SECTOR = 512
CAPACITY = 64 * 1024 * 1024
PAGE = struct.Struct('<256H')
WORD = struct.Struct('<H')


def encode(values):
    items = tuple(values)
    if not items or len(items) > POINTS:
        raise ValueError('invalid sample count')
    return struct.pack(f'<{len(items)}H', *items)


def roll_bytes(values):
    data = encode(values)
    if len(data) != POINTS * WORD.size:
        raise ValueError('incomplete roll')
    return data
