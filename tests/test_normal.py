import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from stripstore.samples import POINTS
from stripstore.selection import InvalidSpan
from stripstore.station import Station
from stripstore.terminal import inspect_card


class NormalRun(unittest.TestCase):
    def test_signed_changes_and_detached_card(self):
        with TemporaryDirectory() as tmp:
            directory = Path(tmp) / 'station'
            card = Path(tmp) / 'field'
            station = Station(directory, [8] * POINTS)
            old = station.view()
            self.assertEqual(station.correct(255, [0, 65535, 0]), 1)
            self.assertEqual(old.sample(255), 8)
            self.assertEqual(station.release(), 1)
            station.take(card)
            station.correct(255, [31])
            station.release()
            self.assertEqual(inspect_card(card, 255, 257)[0], 0)
            self.assertEqual(inspect_card(card, 256, 256)[0], 65535)
            self.assertEqual(inspect_card(card, 0, POINTS - 1)[0], 8)
            for lo, hi in [(-1, 1), (9, 8), (0, POINTS)]:
                with self.assertRaises(InvalidSpan):
                    inspect_card(card, lo, hi)
            reopened = Station(directory)
            self.assertEqual(reopened.view().sample(255), 31)
            self.assertEqual(reopened.correct(0, [12]), 3)

    def test_short_wal_tail_allows_continued_acquisition(self):
        with TemporaryDirectory() as tmp:
            station = Station(tmp, [5] * POINTS)
            station.correct(20, [11, 12])
            with (Path(tmp) / 'corrections.wal').open('ab') as out:
                out.write(b'\x02\x00\x00')
            reopened = Station(tmp)
            self.assertEqual(reopened.view().sample(21), 12)
            self.assertEqual(reopened.correct(21, [17]), 2)
            self.assertEqual(Station(tmp).view().sample(21), 17)
