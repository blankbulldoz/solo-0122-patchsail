from contextlib import contextmanager
from threading import Thread

from client.link import Link
from serve import Server


@contextmanager
def local_service():
    with Server(("127.0.0.1", 0)) as server:
        worker = Thread(target=server.serve_forever, args=(0.03,), daemon=True)
        worker.start()
        try:
            yield Link("http://127.0.0.1:" + str(server.server_port))
        finally:
            server.shutdown()
            worker.join()
