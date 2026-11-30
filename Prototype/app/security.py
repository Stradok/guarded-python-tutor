"""Password hashing (scrypt, standard library) and a small in-memory rate limiter."""
from __future__ import annotations

import base64
import hashlib
import hmac
import os
import threading
import time
from collections import defaultdict, deque

N, R, P, DKLEN = 2**14, 8, 1, 32


def _b64(b: bytes) -> str:
    return base64.b64encode(b).decode("ascii")


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    dk = hashlib.scrypt(password.encode(), salt=salt, n=N, r=R, p=P, dklen=DKLEN)
    return f"scrypt${N}${R}${P}${_b64(salt)}${_b64(dk)}"


def verify_password(password: str, stored: str) -> bool:
    try:
        scheme, n, r, p, salt_b64, dk_b64 = stored.split("$")
        if scheme != "scrypt":
            return False
        salt, expected = base64.b64decode(salt_b64), base64.b64decode(dk_b64)
        dk = hashlib.scrypt(password.encode(), salt=salt, n=int(n), r=int(r), p=int(p),
                            dklen=len(expected))
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(dk, expected)


# A valid hash of a random password: verifying against it for unknown usernames
# keeps login time (and thus username existence) from leaking through timing.
DUMMY_HASH = hash_password(base64.b64encode(os.urandom(12)).decode())


class RateLimiter:
    """Allow at most ``limit`` events per ``window_s`` seconds for each key."""

    SWEEP_AT = 5000          # evict idle keys once this many are tracked

    def __init__(self, limit: int, window_s: float = 60.0, clock=time.monotonic) -> None:
        self.limit, self.window_s, self._clock = limit, window_s, clock
        self._events: dict[str, deque] = {}
        self._lock = threading.Lock()

    def _live(self, key: str, now: float) -> deque:
        q = self._events.get(key)
        if q is None:
            return deque()
        while q and now - q[0] > self.window_s:
            q.popleft()
        if not q:
            del self._events[key]
            return deque()
        return q

    def _sweep(self, now: float) -> None:
        if len(self._events) > self.SWEEP_AT:
            for k in list(self._events):
                self._live(k, now)

    def check(self, key: str) -> bool:
        """Is this key still under its limit? Records nothing."""
        with self._lock:
            return len(self._live(key, self._clock())) < self.limit

    def record(self, key: str) -> None:
        with self._lock:
            now = self._clock()
            self._sweep(now)
            self._events.setdefault(key, deque()).append(now)

    def allow(self, key: str) -> bool:
        """Check and record in one step (use for 'N requests per minute')."""
        with self._lock:
            now = self._clock()
            q = self._live(key, now)
            if len(q) >= self.limit:
                return False
            self._sweep(now)
            self._events.setdefault(key, deque()).append(now)
            return True

    def reset(self, key: str) -> None:
        with self._lock:
            self._events.pop(key, None)
