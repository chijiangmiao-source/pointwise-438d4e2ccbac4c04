import sys
from .protocol import SectorPort
from .reader import measure
from .selection import InvalidSpan


def main(lo, hi):
    port = SectorPort(sys.stdin, sys.stdout)
    try:
        result = measure(port.read, lo, hi)
    except InvalidSpan:
        print('INVALID', flush=True)
    else:
        print(f'VALUE {result}', flush=True)


if __name__ == '__main__':
    main(*map(int, sys.argv[1:]))
