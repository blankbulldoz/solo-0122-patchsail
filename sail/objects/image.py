from dataclasses import dataclass
from hashlib import sha256

from sail.errors import require

BLOCK = 1024
LIMIT = 8 * 1024 * 1024


@dataclass(frozen=True, slots=True)
class Image:
    body: bytes
    digest: bytes

    @classmethod
    def read(cls, body):
        require(len(body) <= LIMIT, "原件超过 8 MiB", 413)
        return cls(body, sha256(body).digest())

    def blocks(self):
        for pos in range(0, len(self.body), BLOCK):
            yield self.body[pos : pos + BLOCK]
