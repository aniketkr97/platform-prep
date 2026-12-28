"""ex03: a worker that drains on SIGTERM (Week 3).

    w = Worker(jobs, handler, grace=30)
    signal.signal(signal.SIGTERM, w.request_stop)
    sys.exit(w.run())

run() takes jobs from `jobs` (a queue.Queue) one at a time and calls handler(job).
After request_stop():
    - no new job starts; jobs still in the queue stay there for another worker
    - the job in flight gets up to `grace` seconds to finish
    - run() returns 0 if it finished (or nothing was running), 1 if it was abandoned
An idle worker must notice the stop within a second.
A handler that raises is counted in w.failed, and the worker carries on.
w.done counts the jobs that succeeded.
"""


class Worker:
    def __init__(self, jobs, handler, grace=30.0):
        raise NotImplementedError

    def request_stop(self, signum=None, frame=None):
        raise NotImplementedError

    def run(self):
        raise NotImplementedError
