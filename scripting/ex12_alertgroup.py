"""ex12: turn an alert storm into a few pages (Week 12).

receive(ts, status, labels) takes one alert event and returns a notification or None.
labels always has: alertname, service, severity ("critical" | "warning"), instance.
status is "firing" or "resolved". ts never goes backwards.

    - Group by (service, alertname, severity). One group = one conversation.
    - First firing instance in a quiet group -> {"kind": "firing", "group": group, "count": firing instances}
    - More events while it's firing -> None, unless `repeat` seconds or more have passed since the
      group's last notification; then a firing event sends "firing" again with the current count.
    - "resolved" is sent once, with count 0, when the last firing instance resolves.
    - Resolving an instance that isn't firing -> None.
    - Inhibition: while any critical group of the same service is firing, warning groups of that
      service send nothing. State is still tracked. A warning group that never sent "firing" since it
      was last quiet never sends "resolved" either. Once the inhibition ends, the next firing event
      of a group that hasn't notified yet sends "firing".
"""


class Grouper:
    def __init__(self, repeat=3600):
        raise NotImplementedError

    def receive(self, ts, status, labels):
        raise NotImplementedError
