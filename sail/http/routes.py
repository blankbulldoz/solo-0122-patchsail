from pathlib import Path

from sail.errors import Refusal, number
from sail.http.materials import materials
from sail.http.response import Reply
from sail.http.transfers import transfer
from sail.objects.samples import PATTERNS

WEB = Path(__file__).resolve().parents[2] / "web"
TYPES = {".html": "text/html", ".js": "text/javascript", ".css": "text/css"}
ASSETS = {"/" + f.name: f for f in WEB.iterdir() if f.suffix in TYPES}
ASSETS["/"] = WEB / "index.html"


def handle_route(service, req):
    path = req.path
    if req.method == "GET":
        if path in ASSETS:
            f = ASSETS[path]
            return Reply(f.read_bytes(), TYPES[f.suffix] + "; charset=utf-8")
        if path == "/sail/live":
            return Reply.json({**service.status(), "patterns": PATTERNS})
        if path == "/sail/item":
            return materials(service, req)
    elif req.method == "POST":
        if path in ("/sail/sample", "/sail/item", "/sail/drop"):
            return materials(service, req)
        if path in ("/sail/pack", "/sail/inspect", "/sail/restore"):
            return transfer(service, req)
        if path in ("/sail/switch", "/sail/undo"):
            mode = req.text("mode") if path.endswith("switch") else None
            with service.lock:
                return Reply.json(
                    service.policy.change(number(req.text("epoch"), 1), mode)
                )
    raise Refusal("入口不存在", 404)
