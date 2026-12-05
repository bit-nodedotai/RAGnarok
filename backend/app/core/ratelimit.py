"""In-memory rate-limiting helpers."""

from collections.abc import Callable as _Callable
from math import isfinite as _isfinite
from time import monotonic as _monotonic

__all__ = ["TokenBucket"]


class TokenBucket:
    """A token bucket that replenishes one token per configured interval."""

    __slots__ = ("_capacity", "_refill_interval", "_tokens", "_updated_at", "_clock")

    def __init__(
        self,
        capacity: int,
        refill_interval: float,
        *,
        clock: _Callable[[], float] = _monotonic,
    ) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        if not _isfinite(refill_interval) or refill_interval <= 0:
            raise ValueError("refill_interval must be finite and positive")

        self._capacity = capacity
        self._refill_interval = refill_interval
        self._tokens = float(capacity)
        self._clock = clock
        self._updated_at = clock()

    def allow(self) -> bool:
        """Consume a token if one is available."""
        self._refill()
        if self._tokens < 1:
            return False
        self._tokens -= 1
        return True

    @property
    def retry_after(self) -> float:
        """Seconds until one token is available, or zero if one is available now."""
        self._refill()
        return max(0.0, (1 - self._tokens) * self._refill_interval)

    def _refill(self) -> None:
        now = self._clock()
        elapsed = now - self._updated_at
        if elapsed <= 0:
            return

        self._tokens = min(
            float(self._capacity),
            self._tokens + elapsed / self._refill_interval,
        )
        self._updated_at = now
