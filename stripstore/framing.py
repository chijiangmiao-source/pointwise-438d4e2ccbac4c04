import struct
import zlib
from .samples import POINTS

HEADER = struct.Struct('<QII')


def frame(sequence, payload):
    return HEADER.pack(sequence, len(payload), zlib.crc32(payload)) + payload


def read_frame(stream):
    header = stream.read(HEADER.size)
    if len(header) != HEADER.size:
        return None
    sequence, length, checksum = HEADER.unpack(header)
    if length > 4 + POINTS * 2:
        raise ValueError('invalid journal length')
    payload = stream.read(length)
    if len(payload) != length:
        return None
    if zlib.crc32(payload) != checksum:
        raise ValueError('journal checksum mismatch')
    return sequence, payload
