from struct import Struct

from sail.errors import require
from sail.objects.image import LIMIT

HEAD = Struct(">4sIII32s32s")
TAG = Struct(">cI")
OFFSET = Struct(">I")
MAGIC = b"PS01"
MAX_SEGMENTS = 16384
MAX_PACKAGE = HEAD.size + MAX_SEGMENTS * (TAG.size + OFFSET.size) + LIMIT + 32


class Cursor:
    def __init__(self, data):
        self.rest = memoryview(data)

    def take(self, size):
        require(size <= len(self.rest), "包内容不完整")
        result = self.rest[:size]
        self.rest = self.rest[size:]
        return result

    def unpack(self, layout):
        return layout.unpack(self.take(layout.size))
