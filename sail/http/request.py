from urllib.parse import parse_qs, urlsplit

from sail.errors import number, require
from sail.wire.layout import MAX_PACKAGE


class Request:
    def __init__(self, handler):
        url = urlsplit(handler.path)
        self.path = url.path
        self.method = handler.command
        self.fields = parse_qs(url.query, keep_blank_values=True)
        require(all(len(v) == 1 for v in self.fields.values()), "参数重复")
        self.handler = handler

    def text(self, key):
        require(key in self.fields, "缺少请求参数")
        return self.fields[key][0]

    def ref(self, key="name"):
        return self.text(key), number(self.text(key + "Rev"), 1)

    def body(self):
        size = number(self.handler.headers.get("Content-Length"))
        require(size <= MAX_PACKAGE, "请求内容过大", 413)
        data = self.handler.rfile.read(size)
        require(len(data) == size, "接收未完成")
        return data
