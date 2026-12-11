from .samples import POINTS


class InvalidSpan(ValueError):
    pass


def validate(lo, hi):
    if not 0 <= lo <= hi < POINTS:
        raise InvalidSpan('无效选段')


def lower(values):
    ordered = sorted(values)
    return ordered[(len(ordered) - 1) // 2]
