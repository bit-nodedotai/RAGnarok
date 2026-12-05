from app.core.ratelimit import TokenBucket


def test_bucket_allows_capacity_then_rejects() -> None:
    bucket = TokenBucket(capacity=3, refill_interval=2.0, clock=lambda: 0.0)

    assert bucket.allow()
    assert bucket.allow()
    assert bucket.allow()
    assert not bucket.allow()
    assert bucket.retry_after == 2.0


def test_bucket_refills_and_reports_retry_after() -> None:
    now = [0.0]
    bucket = TokenBucket(capacity=1, refill_interval=2.0, clock=lambda: now[0])

    assert bucket.allow()
    assert not bucket.allow()
    assert bucket.retry_after == 2.0

    now[0] = 1.0
    assert not bucket.allow()
    assert bucket.retry_after == 1.0

    now[0] = 2.0
    assert bucket.allow()
    assert bucket.retry_after == 2.0
