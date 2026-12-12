"""Measure end-to-end pack requests and retain the service receipts."""

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from math import ceil
from time import perf_counter, sleep

from client.local import local_service


def drive(api, base, target, workers, count, switch=None):
    def request(i):
        start = perf_counter()
        data, meta = api.pack(base, target)
        stop = perf_counter()
        return dict(
            index=i,
            wall=round((stop - start) * 1000, 3),
            bytes=len(data),
            digest=sha256(data).hexdigest(),
            **meta,
        )

    start = perf_counter()
    event = None
    with ThreadPoolExecutor(workers) as pool:
        jobs = [pool.submit(request, i) for i in range(count)]
        if switch:
            while not all(job.done() for job in jobs):
                state = api.live()
                if state["active"] or sum(job.done() for job in jobs) >= count // 3:
                    event = api.call(
                        switch,
                        b"",
                        epoch=state["policy"]["epoch"],
                        **({"mode": "rapid"} if switch == "switch" else {}),
                    )[0]
                    break
                sleep(0.001)
        rows = [job.result() for job in jobs]
    elapsed = perf_counter() - start
    wall = sorted(r["wall"] for r in rows)
    return dict(
        event=event,
        rows=rows,
        p95=wall[ceil(count * 0.95) - 1],
        rate=round(count / elapsed, 2),
        seconds=round(elapsed, 4),
    )


def measure(
    api, pattern="edit", blocks=4096, workers=2, count=16, base_pattern="plain"
):
    if not (1 <= int(workers) <= 4 and 1 <= int(count) <= 512):
        raise ValueError("并发数应为 1 至 4，每段请求数应为 1 至 512")
    a = api.sample("shore", base_pattern, int(blocks))
    b = api.sample("tide", pattern, int(blocks))
    before = api.live()
    windows = {}
    for label, op in [
        ("compact", None),
        ("cross", "switch"),
        ("rapid", None),
        ("return", "undo"),
        ("after", None),
    ]:
        windows[label] = drive(api, a, b, int(workers), int(count), op)
        if op and not windows[label]["event"]:
            raise RuntimeError("请求窗口已结束，请增加请求数")
    return dict(before=before["process"], windows=windows, live=api.live())


if __name__ == "__main__":
    with local_service() as api:
        print(json.dumps(measure(api, *sys.argv[1:]), ensure_ascii=False))
