from stripstore.samples import POINTS

PIVOT = 15 * 256
STOP = 8191


def incident():
    roll = [100] * POINTS
    roll[:PIVOT] = [0] * PIVOT
    for page in range(15, 31):
        start = page * 256
        roll[start:start + 16] = [0] * 16
    return roll
