from collections import deque
from time import monotonic_ns

from sail.errors import require


class Activity:
    def __init__(self):
        self.pending = {}
        self.finished = deque(maxlen=128)
        self.serial = 0

    def accept(self, op, editions, policy):
        require(len(self.pending) < 4, "计算席位已满", 429)
        self.serial += 1
        task = dict(
            ticket=self.serial,
            op=op,
            epoch=policy.epoch,
            mode=policy.mode,
            start=monotonic_ns(),
            editions=[e.info() for e in editions],
        )
        self.pending[self.serial] = task
        return task

    def finish(self, ticket, status, detail):
        task = self.pending.pop(ticket)
        stop = monotonic_ns()
        record = dict(
            **task,
            end=stop,
            ms=round((stop - task["start"]) / 1e6, 3),
            status=status,
            **detail,
        )
        self.finished.append(record)
        return record

    def snapshot(self):
        return dict(
            now=monotonic_ns(),
            active=list(self.pending.values()),
            done=list(self.finished),
        )
