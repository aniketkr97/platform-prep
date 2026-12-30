"""Open-loop load: send at a fixed rate whether or not earlier requests have finished.

usage: python3 load.py RATE [SECONDS]
"""
import math
import os
import sys
import threading
import time
import urllib.error
import urllib.request

rate, seconds = float(sys.argv[1]), float(sys.argv[2]) if len(sys.argv) > 2 else 5
url = f"http://127.0.0.1:{os.getenv('PORT', '8099')}/"
ok, shed, failed, lock = [], [], [], threading.Lock()


def one():
    start = time.monotonic()
    try:
        with urllib.request.urlopen(url, timeout=30):
            bucket = ok
    except urllib.error.HTTPError:
        bucket = shed
    except OSError:
        bucket = failed
    with lock:
        bucket.append((time.monotonic() - start) * 1000)


threads, begin = [], time.monotonic()
for i in range(int(rate * seconds)):
    time.sleep(max(0, begin + i / rate - time.monotonic()))
    threads.append(threading.Thread(target=one))
    threads[-1].start()
for t in threads:
    t.join()
took = time.monotonic() - begin


def pct(values, q):
    return sorted(values)[math.ceil(q * len(values)) - 1] if values else float("nan")


mean = sum(ok) / len(ok) if ok else float("nan")
print(f"offered {rate:5.0f}/s  goodput {len(ok) / took:5.1f}/s  p50 {pct(ok, .5):6.0f} ms  p99 {pct(ok, .99):6.0f} ms  "
      f"in flight ~{len(ok) / took * mean / 1000:5.1f}  503s {len(shed)}  errors {len(failed)}")
