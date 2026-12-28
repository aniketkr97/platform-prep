"""Toy service with a hard capacity: WORKERS requests at a time, SERVICE_MS each.

Capacity = WORKERS / SERVICE_MS. With the defaults: 4 / 0.050 s = 80 requests per second.
QUEUE_MAX limits how many requests may wait. -1 = unbounded. Over the limit: instant 503.
"""
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

WORKERS = int(os.getenv("WORKERS", "4"))
SERVICE = float(os.getenv("SERVICE_MS", "50")) / 1000
QUEUE_MAX = int(os.getenv("QUEUE_MAX", "-1"))

slots = threading.Semaphore(WORKERS)
lock = threading.Lock()
inside = 0  # running + waiting


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        global inside
        with lock:
            shed = QUEUE_MAX >= 0 and inside >= WORKERS + QUEUE_MAX
            if not shed:
                inside += 1
        if shed:
            return self.reply(503)
        try:
            with slots:
                time.sleep(SERVICE)
        finally:
            with lock:
                inside -= 1
        self.reply(200)

    def reply(self, code):
        self.send_response(code)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def log_message(self, *args):
        pass


class Server(ThreadingHTTPServer):
    request_queue_size = 1024
    daemon_threads = True


print(f"capacity = {WORKERS / SERVICE:.0f} req/s, queue limit = {QUEUE_MAX}", flush=True)
Server(("127.0.0.1", int(os.getenv("PORT", "8099"))), Handler).serve_forever()
