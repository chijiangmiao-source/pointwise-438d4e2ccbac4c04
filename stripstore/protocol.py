from .samples import SECTOR


class SectorPort:
    def __init__(self, incoming, outgoing):
        self.incoming = incoming
        self.outgoing = outgoing

    def read(self, number):
        print(f'GET {number}', file=self.outgoing, flush=True)
        line = self.incoming.readline()
        if not line:
            raise EOFError('reader disconnected')
        block = bytes.fromhex(line)
        if len(block) != SECTOR:
            raise IOError('incomplete sector transfer')
        return block
