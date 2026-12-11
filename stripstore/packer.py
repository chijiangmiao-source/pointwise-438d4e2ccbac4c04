import struct

from . import cardfmt
from .samples import PAGE, SECTOR


def _prefix_index(raw):
    """Build the HP and TP prefix histogram blobs.

    HP[j][h] counts samples with high byte ``h`` in blocks ``[0, j)``.
    TP[j][h][l] counts samples with bytes ``(h, l)`` in blocks ``[0, j)``.
    Rows for prefix ``j`` are stored at card sector offsets matching
    ``cardfmt.HP_BASE + j`` and ``cardfmt.TP_BASE + j * 256 + h``.
    Prefix ``0`` is all zero and is supplied by the zero-filled blobs.
    """
    hp_blob = bytearray(cardfmt.PAGES * SECTOR)
    tp_blob = bytearray(cardfmt.PAGES * cardfmt.BYTE_BINS * SECTOR)

    high = [0] * cardfmt.BYTE_BINS
    low = [[0] * cardfmt.BYTE_BINS for _ in range(cardfmt.BYTE_BINS)]

    for block in range(cardfmt.PAGES):
        start = block * SECTOR
        for value in PAGE.unpack_from(raw, start):
            high_byte = value >> 8
            low_byte = value & 0xFF
            high[high_byte] += 1
            low[high_byte][low_byte] += 1

        prefix = block + 1
        # The reader never needs the full-roll prefix (j == PAGES): the last
        # block is always supplied as a raw boundary sector.
        if prefix < cardfmt.PAGES:
            struct.pack_into('<256H', hp_blob, prefix * SECTOR, *high)
            table_offset = prefix * cardfmt.BYTE_BINS * SECTOR
            for high_byte in range(cardfmt.BYTE_BINS):
                row_offset = table_offset + high_byte * SECTOR
                struct.pack_into('<256H', tp_blob, row_offset, *low[high_byte])

    return bytes(hp_blob), bytes(tp_blob)


def build(snapshot, card):
    # The header is the card's first sector; CardWriter splits its first
    # half-sector around the 'half' notification, so the on-disk cut point
    # stays exactly one half-sector into the card.
    card.write(cardfmt.pack_header())
    hp_blob, tp_blob = _prefix_index(snapshot.raw)
    card.write(hp_blob)
    card.write(snapshot.raw)
    card.write(tp_blob)
