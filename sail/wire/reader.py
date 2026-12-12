from dataclasses import dataclass
from hashlib import sha256

from sail.errors import require
from sail.objects.image import LIMIT
from sail.wire.layout import HEAD, MAGIC, MAX_SEGMENTS, OFFSET, TAG, Cursor


@dataclass(frozen=True, slots=True)
class Packet:
    old_size: int
    size: int
    old_hash: bytes
    digest: bytes
    parts: list

    def describe(self):
        borrowed = sum(n for n, src in self.parts if isinstance(src, int))
        return dict(
            base_size=self.old_size,
            target_size=self.size,
            base_sha=self.old_hash.hex(),
            sha=self.digest.hex(),
            segments=len(self.parts),
            reused=borrowed,
            literal=self.size - borrowed,
        )


def parse(raw):
    body = memoryview(raw)[:-32]
    require(
        len(raw) >= HEAD.size + 32 and sha256(body).digest() == raw[-32:],
        "增量包不完整或校验不符",
    )
    cur = Cursor(body)
    magic, old, size, count, original, digest = cur.unpack(HEAD)
    require(
        magic == MAGIC and max(old, size) <= LIMIT and count <= MAX_SEGMENTS,
        "不支持的包头",
    )
    total = 0
    parts = []
    for _ in range(count):
        kind, n = cur.unpack(TAG)
        require(kind in (b"C", b"L") and 0 < n <= size - total, "段类型或长度不符")
        if kind == b"C":
            (src,) = cur.unpack(OFFSET)
            require(src + n <= old, "引用超出底本")
        else:
            src = cur.take(n)
        parts.append((n, src))
        total += n
    require(total == size and not cur.rest, "包尾或目标尺寸不符")
    return Packet(old, size, original, digest, parts)
