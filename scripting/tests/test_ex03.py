import os
import queue
import signal
import subprocess
import sys
import textwrap
import threading
import time
import unittest

from ex03_drain import Worker


def start(w):
    out = []
    t = threading.Thread(target=lambda: out.append(w.run()), daemon=True)
    t.start()
    return t, out


class Test(unittest.TestCase):
    def test_finishes_in_flight_and_leaves_the_rest(self):
        q, started, release = queue.Queue(), threading.Event(), threading.Event()
        for i in range(3):
            q.put(i)

        def handler(job):
            started.set()
            release.wait(5)
        w = Worker(q, handler, grace=5)
        t, out = start(w)
        self.assertTrue(started.wait(2))
        w.request_stop()
        time.sleep(0.05)
        self.assertEqual(out, [])
        release.set()
        t.join(3)
        self.assertEqual((out, w.done, q.qsize()), ([0], 1, 2))

    def test_abandons_after_grace(self):
        q, started, never = queue.Queue(), threading.Event(), threading.Event()
        q.put(1)
        w = Worker(q, lambda j: (started.set(), never.wait(10)), grace=0.2)
        t, out = start(w)
        self.assertTrue(started.wait(2))
        w.request_stop()
        t.join(2)
        never.set()
        self.assertEqual(out, [1])

    def test_idle_worker_stops(self):
        w = Worker(queue.Queue(), print, grace=5)
        t, out = start(w)
        time.sleep(0.05)
        w.request_stop()
        t.join(1.5)
        self.assertEqual(out, [0])

    def test_bad_job_does_not_kill_the_worker(self):
        q = queue.Queue()
        for i in (0, 1):
            q.put(i)
        w = Worker(q, lambda j: 1 / j, grace=1)
        t, out = start(w)
        end = time.time() + 3
        while w.done + w.failed < 2 and time.time() < end:
            time.sleep(0.01)
        w.request_stop()
        t.join(2)
        self.assertEqual((w.done, w.failed, out), (1, 1, [0]))

    def test_real_sigterm(self):
        code = textwrap.dedent("""
            import queue, signal, sys, time
            from ex03_drain import Worker
            q = queue.Queue(); q.put(1); q.put(2)
            def handler(job):
                print("start", job, flush=True); time.sleep(0.5); print("end", job, flush=True)
            w = Worker(q, handler, grace=5)
            signal.signal(signal.SIGTERM, w.request_stop)
            sys.exit(w.run())
        """)
        env = dict(os.environ, PYTHONPATH=os.pathsep.join(sys.path))
        p = subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.PIPE, text=True, env=env)
        first = p.stdout.readline()
        p.send_signal(signal.SIGTERM)
        rest, _ = p.communicate(timeout=10)
        self.assertEqual((first + rest, p.returncode), ("start 1\nend 1\n", 0))
