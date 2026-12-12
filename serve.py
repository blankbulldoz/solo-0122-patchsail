import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from sail.errors import Refusal
from sail.http.request import Request
from sail.http.response import Reply
from sail.http.routes import handle_route
from sail.live.service import Service


class Handler(BaseHTTPRequestHandler):
    def respond(self):
        self.connection.settimeout(15)
        try:
            result = handle_route(self.server.service, Request(self))
        except Refusal as exc:
            result = Reply.json(dict(error=str(exc)), exc.status)
        except TimeoutError:
            result = Reply.json(dict(error="接收超时"), 408)
        self.send_response(result.status)
        self.send_header("Content-Type", result.mime)
        self.send_header("Content-Length", str(len(result.data)))
        self.send_header("Cache-Control", "no-store")
        for k, v in result.headers.items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(result.data)

    do_GET = do_POST = respond

    def log_request(self, *args):
        if os.getenv("SAIL_LOG"):
            super().log_request(*args)


class Server(ThreadingHTTPServer):
    request_queue_size = 64

    def __init__(self, addr):
        self.service = Service()
        super().__init__(addr, Handler)


if __name__ == "__main__":
    with Server(
        (os.getenv("SAIL_BIND", "127.0.0.1"), int(os.getenv("SAIL_PORT", "8762")))
    ) as server:
        print("缀帆已就绪", server.server_address, flush=True)
        server.serve_forever()
