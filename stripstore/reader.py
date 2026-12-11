from . import cardfmt
from .samples import PAGE
from .selection import lower, validate


def _select_within_high(rank, high_counts):
    """Locate the high byte containing the rank-th value (0-based).

    Returns ``(high_byte, rank_within_high_group)``.
    """
    for high_byte, count in enumerate(high_counts):
        if rank < count:
            return high_byte, rank
        rank -= count
    raise ValueError('selection rank outside the segment')


def _select_low(rank, low_counts):
    for low_byte, count in enumerate(low_counts):
        if rank < count:
            return low_byte
        rank -= count
    raise ValueError('selection rank outside the segment')


def measure(read, lo, hi):
    validate(lo, hi)

    header = read(cardfmt.HEADER_SECTOR)
    if header[:len(cardfmt.MAGIC)] != cardfmt.MAGIC:
        raise ValueError('unknown card type')

    # The requested answer is the ceil(point_count / 2)-th smallest value,
    # i.e. the 0-based lower-median rank (count - 1) // 2.
    rank = (hi - lo) // 2

    first_block = lo >> 8
    last_block = hi >> 8

    if first_block == last_block:
        block = PAGE.unpack(read(cardfmt.RAW_BASE + first_block))
        segment = block[(lo & 0xFF):(hi & 0xFF) + 1]
        return lower(segment)

    # The two partial boundary blocks are read raw (one sector each).
    left = PAGE.unpack(read(cardfmt.RAW_BASE + first_block))[(lo & 0xFF):]
    right = PAGE.unpack(read(cardfmt.RAW_BASE + last_block))[:(hi & 0xFF) + 1]

    left_high = [0] * cardfmt.BYTE_BINS
    right_high = [0] * cardfmt.BYTE_BINS
    for value in left:
        left_high[value >> 8] += 1
    for value in right:
        right_high[value >> 8] += 1

    # Full blocks strictly between the boundary blocks are described by
    # prefix-histogram differences: middle = prefix[q] - prefix[p] with
    # p = first_block + 1 and q = last_block.
    prefix_left = first_block + 1
    prefix_right = last_block

    middle_high = [0] * cardfmt.BYTE_BINS
    if prefix_left < prefix_right:
        right_row = PAGE.unpack(read(cardfmt.HP_BASE + prefix_right))
        left_row = PAGE.unpack(read(cardfmt.HP_BASE + prefix_left))
        for high_byte in range(cardfmt.BYTE_BINS):
            middle_high[high_byte] = right_row[high_byte] - left_row[high_byte]

    high_counts = [
        left_high[h] + right_high[h] + middle_high[h]
        for h in range(cardfmt.BYTE_BINS)
    ]
    high_byte, rank_in_group = _select_within_high(rank, high_counts)

    # Resolve the low byte inside the chosen high-byte group.
    low_counts = [0] * cardfmt.BYTE_BINS
    if prefix_left < prefix_right:
        right_row = PAGE.unpack(
            read(cardfmt.TP_BASE + prefix_right * cardfmt.BYTE_BINS + high_byte)
        )
        left_row = PAGE.unpack(
            read(cardfmt.TP_BASE + prefix_left * cardfmt.BYTE_BINS + high_byte)
        )
        for low_byte in range(cardfmt.BYTE_BINS):
            low_counts[low_byte] = right_row[low_byte] - left_row[low_byte]

    for value in left:
        if value >> 8 == high_byte:
            low_counts[value & 0xFF] += 1
    for value in right:
        if value >> 8 == high_byte:
            low_counts[value & 0xFF] += 1

    low_byte = _select_low(rank_in_group, low_counts)
    return (high_byte << 8) | low_byte
