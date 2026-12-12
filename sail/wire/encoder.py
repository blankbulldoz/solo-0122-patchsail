from hashlib import sha256

from sail.wire.layout import HEAD, MAGIC, OFFSET, TAG


def encode(base, target, spans):
    raw = bytearray(
        HEAD.pack(
            MAGIC,
            len(base.body),
            len(target.body),
            len(spans),
            base.digest,
            target.digest,
        )
    )
    view = memoryview(target.body)
    for span in spans:
        if span.source is None:
            raw.extend(TAG.pack(b"L", span.size))
            raw.extend(view[span.start : span.start + span.size])
        else:
            raw.extend(TAG.pack(b"C", span.size))
            raw.extend(OFFSET.pack(span.source))
    raw.extend(sha256(raw).digest())
    return bytes(raw)
