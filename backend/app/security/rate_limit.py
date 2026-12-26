"""Limits how often something may happen, to protect passwords and the Groq quota."""

import time
from collections import defaultdict, deque
from collections.abc import Hashable
from threading import Lock

from fastapi import HTTPException

MAX_KEYS = 10_000


class RateLimit:
    """Allows a number of events per key in a sliding window of time.

    The counts are in memory. That is enough for one server process, and a restart clears them.
    With several processes, they would have to move to a shared store such as Redis.
    """

    def __init__(self, limit: int, minutes: int):
        self.limit = limit
        self.seconds = minutes * 60
        self.events: defaultdict[Hashable, deque[float]] = defaultdict(deque)
        self.lock = Lock()

    def check(self, key: Hashable) -> None:
        """Raise a 429 error if the key has used up its limit."""
        with self.lock:
            events = self.events.get(key)
            if not events:
                return
            self.forget_old(events)
            if len(events) < self.limit:
                return
            wait = int(events[0] + self.seconds - time.monotonic()) + 1
        minutes = -(-wait // 60)
        raise HTTPException(
            429,
            f"Too many attempts. Try again in {minutes} minute{'s' if minutes > 1 else ''}.",
            headers={"Retry-After": str(wait)},
        )

    def add(self, key: Hashable) -> None:
        with self.lock:
            if len(self.events) >= MAX_KEYS:
                self.remove_idle_keys()
            self.events[key].append(time.monotonic())

    def remove_idle_keys(self) -> None:
        for key in list(self.events):
            self.forget_old(self.events[key])
            if not self.events[key]:
                del self.events[key]

    def forget_old(self, events: deque[float]) -> None:
        while events and events[0] <= time.monotonic() - self.seconds:
            events.popleft()
