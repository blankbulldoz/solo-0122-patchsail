from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Span:
    start: int
    size: int
    source: int | None

    def follows(self, offset):
        if self.source is None:
            return offset is None
        return self.source + self.size == offset


def coalesce(blocks, locate):
    last = None
    cursor = 0
    for block in blocks:
        offset = locate(block)
        if last and last.follows(offset):
            last = Span(last.start, last.size + len(block), last.source)
        else:
            if last:
                yield last
            last = Span(cursor, len(block), offset)
        cursor += len(block)
    if last:
        yield last
