import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from stripstore.samples import POINTS
from stripstore.station import Station
from stripstore.terminal import inspect_card
from .rolls import PIVOT, STOP, incident

EXIT = {'half': 71, 'durable': 72}


def interrupt(directory, edge):
    station = Station(directory)
    before = station.view()
    with ThreadPoolExecutor(max_workers=1) as acquisition:
        def correct_and_compare():
            station.correct(PIVOT, [100])
            return before.median(0, STOP), station.view().median(0, STOP)

        def notify(event):
            if event == 'half':
                old, new = acquisition.submit(correct_and_compare).result(timeout=20)
                print(f'paused old_um={old} new_um={new}', flush=True)
                if (old, new) != (0, 100):
                    raise AssertionError('incorrect live read points')
            if event == edge:
                os._exit(EXIT[edge])

        station.release(notify)
    raise RuntimeError('press returned without interruption')


def cycle(root, edge):
    directory = Path(root) / edge
    card = Path(root) / f'{edge}.field'
    station = Station(directory, [7] * POINTS)
    station.release()
    station.correct(0, incident())
    del station
    command = [sys.executable, '-B', '-m', 'trials.power', str(directory), edge]
    result = subprocess.run(command, capture_output=True, text=True, timeout=60)
    if result.returncode != EXIT[edge]:
        raise RuntimeError(f'{edge} interruption status={result.returncode} {result.stderr}')
    print(result.stdout, end='')
    if edge == 'half' and (directory / 'press.part').stat().st_size != 256:
        raise AssertionError('cut was outside first half-sector')
    station = Station(directory)
    station.take(card)
    tag, _ = inspect_card(card, PIVOT, PIVOT)
    released, _ = inspect_card(card, 0, STOP)
    signed = station.view().sample(PIVOT)
    station.release()
    del station
    reopened = Station(directory)
    reopened.take(card)
    renewed, _ = inspect_card(card, 0, STOP)
    next_tag, _ = inspect_card(card, PIVOT, PIVOT)
    print(f'cut={edge} issued_point={tag} signed_point={signed} renewed_um={renewed}')
    if (tag, signed, renewed, next_tag) != (7 if edge == 'half' else 0, 100, 100, 100):
        raise AssertionError(f'incorrect issue or continuation after {edge}')
    return released


if __name__ == '__main__':
    interrupt(Path(sys.argv[1]), sys.argv[2])
