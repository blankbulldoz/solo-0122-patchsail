import json
from dataclasses import dataclass, field


@dataclass
class Reply:
    data: bytes
    mime: str
    status: int = 200
    headers: dict = field(default_factory=dict)

    @classmethod
    def json(cls, value, status=200):
        return cls(
            json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode(),
            "application/json; charset=utf-8",
            status,
        )

    @classmethod
    def file(cls, data, name):
        return cls(
            data,
            "application/octet-stream",
            headers={"Content-Disposition": f'attachment; filename="{name}"'},
        )

    def marked(self, record):
        for key in ("ticket", "mode", "epoch", "ms", "reused", "segments", "sha"):
            if key in record:
                self.headers["X-Sail-" + key] = str(record[key])
        return self
