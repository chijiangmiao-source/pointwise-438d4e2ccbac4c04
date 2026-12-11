import struct
import zlib
from .durable import replace_bytes
from .samples import POINTS
from .snapshot import Snapshot

HEADER = struct.Struct('<4sQI')


def save(path, snapshot):
    header = HEADER.pack(b'SCP1', snapshot.revision, zlib.crc32(snapshot.raw))
    replace_bytes(path, header + snapshot.raw)


def load(path):
    data = path.read_bytes()
    magic, revision, checksum = HEADER.unpack_from(data)
    raw = data[HEADER.size:]
    if magic != b'SCP1' or len(raw) != 2 * POINTS or zlib.crc32(raw) != checksum:
        raise ValueError('invalid station checkpoint')
    return Snapshot(revision, raw)
