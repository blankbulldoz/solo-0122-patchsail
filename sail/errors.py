class Refusal(Exception):
    def __init__(self, reason, status=400):
        super().__init__(reason)
        self.status = status


def require(ok, reason, status=400):
    if not ok:
        raise Refusal(reason, status)


def number(value, low=0, high=2**63 - 1):
    require(
        isinstance(value, str)
        and value.isascii()
        and value.isdecimal()
        and len(value) <= 19,
        "需要非负整数",
    )
    n = int(value)
    require(low <= n <= high, "数值超出范围")
    return n
