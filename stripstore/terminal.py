import subprocess
import sys
from .device import ReadWindow
from .selection import InvalidSpan


def inspect_card(path, lo, hi):
    with open(path, 'rb', buffering=0) as medium:
        window = ReadWindow(medium)
        command = [sys.executable, '-B', '-m', 'stripstore.cabin', str(lo), str(hi)]
        child = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        try:
            for line in child.stdout:
                fields = line.split()
                if fields[:1] == ['GET'] and len(fields) == 2:
                    block = window.read(int(fields[1]))
                    print(block.hex(), file=child.stdin, flush=True)
                    continue
                if fields == ['INVALID']:
                    if child.wait(timeout=10) == 0:
                        raise InvalidSpan('无效选段')
                if fields[:1] == ['VALUE'] and len(fields) == 2:
                    if child.wait(timeout=10) == 0:
                        return int(fields[1]), tuple(window.trace)
                raise RuntimeError('field reader protocol error')
            raise RuntimeError(f'field reader disconnected, status {child.wait()}')
        finally:
            if child.poll() is None:
                child.kill()
            child.wait()
            child.stdin.close()
            child.stdout.close()
