from sail.delta.lookup import ENGINES
from sail.delta.spans import coalesce
from sail.wire.encoder import encode


def build(base, target, mode):
    locate = ENGINES[mode](base)
    spans = list(coalesce(target.blocks(), locate))
    reused = sum(s.size for s in spans if s.source is not None)
    data = encode(base, target, spans)
    return data, dict(
        reused=reused, segments=len(spans), size=len(data), sha=target.digest.hex()
    )
