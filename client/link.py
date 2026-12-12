import json
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class Link:
    def __init__(self, origin):
        self.origin = origin.rstrip("/") + "/sail/"

    def call(self, route, body=None, **fields):
        url = self.origin + route + "?" + urlencode(fields)
        try:
            with urlopen(Request(url, data=body), timeout=20) as resp:
                data = resp.read()
                if resp.headers.get_content_type() == "application/json":
                    data = json.loads(data)
                return data, {
                    k.lower()[7:]: v
                    for k, v in resp.headers.items()
                    if k.lower().startswith("x-sail-")
                }
        except HTTPError as exc:
            raise RuntimeError(exc.code, json.loads(exc.read())["error"]) from exc

    def sample(self, name, pattern, blocks, expected=0):
        return self.call(
            "sample", b"", name=name, expected=expected, pattern=pattern, blocks=blocks
        )[0]

    def pack(self, a, b):
        return self.call(
            "pack",
            b"",
            base=a["name"],
            baseRev=a["rev"],
            target=b["name"],
            targetRev=b["rev"],
        )

    def live(self):
        return self.call("live")[0]
