from hashlib import shake_256

from sail.errors import require
from sail.objects.image import BLOCK, Image

PATTERNS = {
    "plain": "原序",
    "turn": "轮移",
    "back": "逆排",
    "slip": "前插",
    "edit": "间改",
    "other": "异源",
    "same": "复写",
    "twins": "双列",
    "short": "尾缺",
}


def make_sample(mode, count):
    require(mode in PATTERNS, "没有这个样本")
    require(mode != "twins" or count % 2 == 0, "双列需要偶数块")

    def one(i):
        if mode == "turn":
            i = (i + count // 4) % count
        if mode == "back":
            i = count - 1 - i
        if mode == "same":
            i = 0
        if mode == "twins":
            i %= count // 2
        salt = "ocean" if mode == "other" or (mode == "edit" and not i % 16) else "sail"
        return shake_256(f"{salt}/{i}".encode()).digest(BLOCK)

    data = b"".join(one(i) for i in range(count))
    if mode == "slip":
        data = b"+" * 17 + data[:-17]
    if mode == "short":
        data = data[:-37]
    return Image.read(data)
