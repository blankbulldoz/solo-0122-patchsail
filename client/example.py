"""Make one file handoff on a short-lived local HTTP service."""

import json
import sys
from hashlib import sha256

from client.local import local_service


def handoff(api, action, pattern="edit", blocks=512):
    a = api.sample("atlas", "plain", blocks)
    if action == "sample":
        return a
    ref = dict(name="atlas", nameRev=a["rev"])
    if action == "download":
        data, _ = api.call("item", **ref)
        return dict(size=len(data), sha=sha256(data).hexdigest())
    if action == "upload":
        return api.call("item", b"patchsail" * 138, name="reef", expected=0)[0]
    if action == "replace":
        return api.sample("atlas", pattern, blocks, a["rev"])
    if action == "drop":
        return api.call("drop", b"", **ref)[0]
    b = api.sample("drift", pattern, blocks)
    raw, info = api.pack(a, b)
    if action == "pack":
        return dict(bytes=len(raw), digest=sha256(raw).hexdigest(), **info)
    if action == "inspect":
        return api.call("inspect", raw)[0]
    if action == "restore":
        result, meta = api.call("restore", raw, base="atlas", baseRev=a["rev"])
        return dict(
            received=sha256(result).hexdigest(),
            target=b["sha"],
            bytes=len(result),
            ticket=meta["ticket"],
        )
    if action == "switch":
        change = api.call("switch", b"", epoch=1, mode="rapid")[0]
        return [change, api.pack(a, b)[1]]
    if action == "undo":
        api.call("switch", b"", epoch=1, mode="rapid")
        return [api.call("undo", b"", epoch=2)[0], api.pack(a, b)[1]]
    if action == "live":
        return api.live()
    raise ValueError("请选择有效操作")


if __name__ == "__main__":
    with local_service() as api:
        print(json.dumps(handoff(api, sys.argv[1], *sys.argv[2:]), ensure_ascii=False))
