import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from trials.power import cycle
from trials.rolls import STOP, incident
from .station import Station
from .terminal import inspect_card


def run(check=False):
    with TemporaryDirectory() as work:
        root = Path(work)
        station = Station(root / 'mill', incident())
        raw = station.view()
        station.release()
        card = root / 'field.card'
        station.take(card)
        results = []
        for lo in (0, 1):
            value, trace = inspect_card(card, lo, STOP)
            reference = raw.median(lo, STOP)
            print(f'window={lo}..{STOP} reference_um={reference} card_um={value} sectors={len(trace)}', flush=True)
            results.append((value, reference))
        previous = cycle(root, 'half')
        completed = cycle(root, 'durable')
        print(f'reopened_window_um half={previous} durable={completed}', flush=True)
        if check:
            if results[0] == (100, 0):
                print('STRIP_MEDIAN_MISMATCH', flush=True)
                return 1
            if any(value != ref for value, ref in results) or (previous, completed) != (7, 0):
                raise AssertionError('incorrect selected thickness')
    return 0


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    raise SystemExit(run(parser.parse_args().check))
