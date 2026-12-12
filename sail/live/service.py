from threading import Lock

from sail.delta.plan import build
from sail.delta.restore import restore
from sail.errors import Refusal
from sail.live.activity import Activity
from sail.live.policy import Policy
from sail.live.process import Process
from sail.objects.catalog import Catalog
from sail.wire.reader import parse


class Service:
    def __init__(self):
        self.lock = Lock()
        self.catalog = Catalog()
        self.activity = Activity()
        self.policy = Policy()
        self.process = Process()

    def status(self):
        sample = self.process.sample()
        with self.lock:
            return dict(
                process=sample,
                policy=self.policy.status(),
                changes=list(self.policy.changes),
                items=self.catalog.listing(),
                **self.activity.snapshot(),
            )

    def run(self, op, refs, raw):
        with self.lock:
            versions = [self.catalog.get(*ref) for ref in refs]
            task = self.activity.accept(op, versions, self.policy)
        code = 500
        detail = {}
        try:
            if op == "pack":
                result, detail = build(
                    versions[0].image, versions[1].image, task["mode"]
                )
            else:
                packet = parse(raw)
                detail = packet.describe()
                result = (
                    detail if op == "inspect" else restore(versions[0].image, packet)
                )
            code = 200
        except Refusal as exc:
            code = exc.status
            raise
        finally:
            with self.lock:
                record = self.activity.finish(task["ticket"], code, detail)
        return result, record
