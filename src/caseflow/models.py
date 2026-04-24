from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, time, timezone

UTC = timezone.utc
WEEKDAY_INDEX = {
    "mon": 0,
    "tue": 1,
    "wed": 2,
    "thu": 3,
    "fri": 4,
    "sat": 5,
    "sun": 6,
}


def parse_datetime(value: str) -> datetime:
    moment = datetime.fromisoformat(value)
    if moment.tzinfo is None:
        raise ValueError(f"Expected timezone-aware datetime, got {value!r}")
    return moment.astimezone(UTC)


def parse_date(value: str) -> date:
    return date.fromisoformat(value)


def parse_time(value: str) -> time:
    parsed = time.fromisoformat(value)
    if parsed.tzinfo is not None:
        raise ValueError(f"Expected plain local time, got {value!r}")
    return parsed


@dataclass(frozen=True)
class BusinessWindow:
    start: time
    end: time

    def bounds_for(self, day: date) -> tuple[datetime, datetime]:
        start_at = datetime.combine(day, self.start, tzinfo=UTC)
        end_at = datetime.combine(day, self.end, tzinfo=UTC)
        if end_at <= start_at:
            raise ValueError("Business window end must be after start")
        return start_at, end_at


@dataclass(frozen=True)
class TeamPolicy:
    name: str
    business_hours: dict[int, BusinessWindow]
    holidays: frozenset[date] = field(default_factory=frozenset)
    first_response_minutes: dict[str, int] = field(default_factory=dict)
    resolution_minutes: dict[str, int] = field(default_factory=dict)

    def window_for(self, day: date) -> BusinessWindow | None:
        if day in self.holidays:
            return None
        return self.business_hours.get(day.weekday())

    def target_minutes(self, severity: str, deadline_type: str) -> int:
        severity_key = severity.lower()
        if deadline_type == "first_response":
            source = self.first_response_minutes
        elif deadline_type == "resolution":
            source = self.resolution_minutes
        else:
            raise ValueError(f"Unknown deadline type: {deadline_type}")

        try:
            return source[severity_key]
        except KeyError as exc:
            raise KeyError(
                f"Missing {deadline_type} target for severity {severity_key!r} in team {self.name!r}"
            ) from exc


@dataclass(frozen=True)
class Ticket:
    id: str
    team: str
    subject: str
    requester: str
    channel: str
    customer_tier: str
    severity: str
    status: str
    created_at: datetime
    first_responded_at: datetime | None = None
    resolved_at: datetime | None = None
    tags: tuple[str, ...] = ()

    @property
    def deadline_type(self) -> str | None:
        status_key = self.status.lower()
        if self.resolved_at is not None or status_key == "resolved":
            return None
        if status_key == "waiting":
            return None
        if self.first_responded_at is None:
            return "first_response"
        return "resolution"

    @property
    def requires_attention(self) -> bool:
        return self.deadline_type is not None


@dataclass(frozen=True)
class PlannedTicket:
    ticket: Ticket
    deadline_type: str
    due_at: datetime
    remaining_business_minutes: int
    business_age_minutes: int
    risk: str
    score: int
