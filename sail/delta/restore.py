from hashlib import sha256

from sail.errors import require


def restore(base, packet):
    require(
        len(base.body) == packet.old_size and base.digest == packet.old_hash,
        "底本与包不匹配",
        409,
    )
    original = memoryview(base.body)
    output = bytearray()
    for size, src in packet.parts:
        if isinstance(src, int):
            output.extend(original[src : src + size])
        else:
            output.extend(src)
    require(sha256(output).digest() == packet.digest, "复原内容与目标不符")
    return bytes(output)
