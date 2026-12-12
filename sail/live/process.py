from os import getpid
from pathlib import Path
from time import monotonic_ns, process_time_ns
from uuid import uuid4


class Process:
    def __init__(self):
        self.birth = monotonic_ns()
        self.instance = uuid4().hex

    def sample(self):
        result = dict(
            pid=getpid(),
            instance=self.instance,
            uptime_ms=(monotonic_ns() - self.birth) // 1000000,
            cpu_ms=process_time_ns() // 1000000,
        )
        try:
            for line in Path("/proc/self/status").read_text().splitlines():
                if line.startswith(("VmRSS:", "VmHWM:", "Threads:")):
                    key, value, *_ = line.split()
                    result[key[:-1]] = int(value)
        except OSError:
            pass
        return result
