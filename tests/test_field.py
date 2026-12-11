import random
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from stripstore.samples import POINTS
from stripstore.station import Station
from stripstore.terminal import inspect_card
from trials.power import cycle
from trials.rolls import PIVOT, STOP, incident


class FieldRun(unittest.TestCase):
    def test_deciding_sample_on_two_detached_cards(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            station = Station(root / 'station', incident())
            first, second = root / 'first', root / 'second'
            station.release()
            station.take(first)
            station.correct(PIVOT, [100])
            station.release()
            station.take(second)
            for card, lo, expected in [(first, 0, 0), (first, 1, 100), (second, 0, 100)]:
                with self.subTest(card=card.name, lo=lo):
                    self.assertEqual(inspect_card(card, lo, STOP)[0], expected)

    def test_full_width_roll(self):
        randomizer = random.Random(3901)
        data = [randomizer.randrange(65536) for _ in range(POINTS)]
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            station = Station(root / 'station', data)
            station.release()
            card = root / 'field'
            station.take(card)
            self.assertLessEqual(card.stat().st_size, 64 * 1024 * 1024)
            spans = [(0, POINTS - 1), (1, 65534), (65535, 65535), (251, 256)]
            for _ in range(16):
                spans.append(tuple(sorted(randomizer.sample(range(POINTS), 2))))
            for lo, hi in spans:
                with self.subTest(lo=lo, hi=hi):
                    value, trace = inspect_card(card, lo, hi)
                    expected = sorted(data[lo:hi + 1])[(hi - lo) // 2]
                    self.assertEqual(value, expected)
                    self.assertLessEqual(len(trace), 12)

    def test_interrupted_release(self):
        with TemporaryDirectory() as tmp:
            for edge, expected in [('half', 7), ('durable', 0)]:
                with self.subTest(edge=edge):
                    self.assertEqual(cycle(tmp, edge), expected)
