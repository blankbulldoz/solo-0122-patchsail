from collections import deque
from time import monotonic_ns

from sail.delta.lookup import ENGINES
from sail.errors import require


class Policy:
    def __init__(self):
        self.mode = "compact"
        self.previous = None
        self.epoch = 1
        self.changes = deque(maxlen=32)

    def status(self):
        return dict(mode=self.mode, previous=self.previous, epoch=self.epoch)

    def change(self, expected, mode=None):
        require(self.epoch == expected, "策略已变化，请刷新", 409)
        rollback = mode is None
        if rollback:
            require(self.previous, "没有可退回的档位", 409)
            mode = self.previous
        require(mode in ENGINES, "档位无效")
        require(mode != self.mode, "该档位已经生效", 409)
        self.previous, self.mode = self.mode, mode
        self.epoch += 1
        event = dict(**self.status(), at=monotonic_ns(), rollback=rollback)
        self.changes.append(event)
        return event
