from pathlib import Path
from .cartridge import collect
from .ledger import Ledger
from .shelf import Shelf


class Station:
    def __init__(self, directory, initial=None):
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)
        self.ledger = Ledger(directory, initial)
        self.shelf = Shelf(directory)

    def view(self):
        return self.ledger.view()

    def correct(self, first, values):
        return self.ledger.correct(first, values)

    def release(self, hook=lambda event: None):
        return self.shelf.issue(self.ledger, hook)

    def take(self, path):
        collect(self.shelf.visible, path)
