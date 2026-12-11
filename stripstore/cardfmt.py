"""Self-contained card geometry for the off-station reader.

A card is a sequence of 512-byte sectors.  The reader may touch at most
``READ_WINDOW_SECTORS`` sectors per query (the roll header is counted), so the
card carries a two-level byte histogram index that makes an exact range
lower-median answer reachable with a constant, small number of reads:

* sector 0                 : ``HEADER_SECTOR`` magic/geometry header
* sectors 1 .. PAGES        : ``HP[j]`` prefix high-byte histograms
* sectors HP_BASE ..        : raw 256-sample blocks (one sector per block)
* sectors RAW_BASE ..      : ``TP[j][h]`` prefix low-byte histograms per high byte

All counters are uint16.  The reader only ever asks for prefix boundaries
``j <= PAGES - 1`` (255), whose counts are at most 256 * 255 = 65280, so
uint16 cannot overflow.
"""

import struct

from .samples import POINTS, SECTOR

WORD = 2
BLOCK_POINTS = SECTOR // WORD          # 256 uint16 samples fit in one sector
PAGES = POINTS // BLOCK_POINTS         # 256 aligned sample blocks
BYTE_BINS = 256                        # high/low byte value domain

MAGIC = b'STRIP2'
FORMAT_VERSION = 2

HEADER_SECTOR = 0
HEADER_SIZE = SECTOR

# HP table: PAGES rows of BYTE_BINS uint16 high-byte counts, one row/sector.
HP_BASE = 1

# Raw roll: PAGES sectors, block ``b`` lives at RAW_BASE + b.
RAW_BASE = HP_BASE + PAGES

# TP table: PAGES prefixes * BYTE_BINS high bytes, each row is BYTE_BINS
# uint16 low-byte counts (exactly one sector).
TP_BASE = RAW_BASE + PAGES

CARD_SECTORS = TP_BASE + PAGES * BYTE_BINS
CARD_SIZE = CARD_SECTORS * SECTOR

# The field device grants at most 12 sector reads per cold reader run.
READ_WINDOW_SECTORS = 12

HEADER_PACK = struct.Struct('<6sHI')


def pack_header():
    return HEADER_PACK.pack(MAGIC, FORMAT_VERSION, POINTS).ljust(SECTOR, b'\0')
