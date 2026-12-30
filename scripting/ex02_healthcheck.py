"""ex02: concurrent endpoint checker (Week 2).

`probe(target, timeout)` is given to you. It returns an HTTP status, or raises:
    OSError (TimeoutError and ConnectionError are subclasses)  -> the target is down
    anything else                                              -> the checker is broken

check_all returns {target: (state, detail)}:
    ("up", status)      status 200-399
    ("down", status)    any other status
    ("down", "<exception class name>")   the probe raised an OSError
    ("error", "<exception class name>")  the probe raised anything else

Rules: never more than `workers` probes at once, and never one at a time when more could run.
One bad target never stops the others. Duplicate targets are probed once.
"""


def check_all(targets, probe, workers=10, timeout=2.0):
    raise NotImplementedError
