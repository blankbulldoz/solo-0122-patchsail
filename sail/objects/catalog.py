import re
from dataclasses import dataclass

from sail.errors import require
from sail.objects.image import LIMIT, Image


@dataclass(frozen=True, slots=True)
class Edition:
    name: str
    rev: int
    image: Image

    def info(self):
        return dict(
            name=self.name,
            rev=self.rev,
            size=len(self.image.body),
            sha=self.image.digest.hex(),
        )


class Catalog:
    """All directory operations run under the service lock."""

    def __init__(self):
        self.current = {}
        self.serial = 0

    def put(self, name, expected, image):
        require(re.fullmatch("[A-Za-z0-9_-]{1,32}", name), "原件名称不合要求")
        old = self.current.get(name)
        require(expected == (old.rev if old else 0), "原件已变化，请重新选取", 409)
        used = sum(len(v.image.body) for v in self.current.values() if v is not old)
        require(
            (old or len(self.current) < 24) and used + len(image.body) <= 8 * LIMIT,
            "原件空间或件数已满",
            409,
        )
        self.serial += 1
        edition = Edition(name, self.serial, image)
        self.current[name] = edition
        return edition.info()

    def get(self, name, rev):
        item = self.current.get(name)
        require(item, "找不到原件", 404)
        require(item.rev == rev, "件号已变化", 409)
        return item

    def remove(self, name, rev):
        item = self.get(name, rev)
        del self.current[name]
        return item.info()

    def listing(self):
        return [item.info() for item in self.current.values()]
