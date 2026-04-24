from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

from .models import TeamPolicy

UTC = timezone.utc
ONE_MINUTE = timedelta(minutes=1)


def normalize(moment: datetime) -> datetime:
    if moment.tzinfo is None:
        raise ValueError("Expected timezone-aware datetime")
    return moment.astimezone(UTC)


def next_business_moment(moment: datetime, policy: TeamPolicy) -> datetime:
    current = normalize(moment)

    for _ in range(370):
        window = policy.window_for(current.date())
        if window is None:
            current = datetime.combine(current.date() + timedelta(days=1), datetime.min.time(), tzinfo=UTC)
            continue

        window_start, window_end = window.bounds_for(current.date())
        if current < window_start:
            return window_start
        if window_start <= current < window_end:
            return current

        current = datetime.combine(current.date() + timedelta(days=1), datetime.min.time(), tzinfo=UTC)

    raise RuntimeError(f"Could not find a business window for team {policy.name!r}")


def add_business_minutes(start: datetime, minutes: int, policy: TeamPolicy) -> datetime:
    if minutes < 0:
        raise ValueError("Minutes must be non-negative")

    current = next_business_moment(start, policy)
    remaining = minutes

    if remaining == 0:
        return current

    while remaining > 0:
        window = policy.window_for(current.date())
        if window is None:
            current = next_business_moment(current + timedelta(days=1), policy)
            continue

        _, window_end = window.bounds_for(current.date())
        available = int((window_end - current).total_seconds() // 60)

        if remaining <= available:
            return current + timedelta(minutes=remaining)

        remaining -= available
        current = next_business_moment(window_end + ONE_MINUTE, policy)

    return current


def business_minutes_between(start: datetime, end: datetime, policy: TeamPolicy) -> int:
    start_at = normalize(start)
    end_at = normalize(end)

    if start_at == end_at:
        return 0
    if end_at < start_at:
        return -business_minutes_between(end_at, start_at, policy)

    current = next_business_moment(start_at, policy)
    total = 0

    while current < end_at:
        window = policy.window_for(current.date())
        if window is None:
            current = next_business_moment(current + timedelta(days=1), policy)
            continue

        _, window_end = window.bounds_for(current.date())
        stop_at = min(window_end, end_at)
        if stop_at > current:
            total += int((stop_at - current).total_seconds() // 60)

        if stop_at == end_at:
            return total

        current = next_business_moment(window_end + ONE_MINUTE, policy)

    return total


def business_day(date_value: date, policy: TeamPolicy) -> bool:
    return policy.window_for(date_value) is not None
