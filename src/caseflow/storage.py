from __future__ import annotations

import json
from pathlib import Path

from .models import BusinessWindow, TeamPolicy, Ticket, parse_date, parse_datetime, parse_time


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def default_data_dir() -> Path:
    return repo_root() / "data"


def _read_json(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def load_team_policies(path: Path | None = None) -> dict[str, TeamPolicy]:
    source = path or default_data_dir() / "teams.json"
    policies: dict[str, TeamPolicy] = {}

    for row in _read_json(source):
        business_hours = {
            weekday_index: BusinessWindow(
                start=parse_time(bounds[0]),
                end=parse_time(bounds[1]),
            )
            for weekday_name, bounds in row["business_hours"].items()
            for weekday_index in [weekday_name_to_index(weekday_name)]
        }
        policy = TeamPolicy(
            name=row["name"],
            business_hours=business_hours,
            holidays=frozenset(parse_date(value) for value in row.get("holidays", [])),
            first_response_minutes=dict(row["first_response_minutes"]),
            resolution_minutes=dict(row["resolution_minutes"]),
        )
        policies[policy.name] = policy

    return policies


def load_tickets(path: Path | None = None) -> list[Ticket]:
    source = path or default_data_dir() / "tickets.json"
    tickets: list[Ticket] = []

    for row in _read_json(source):
        tickets.append(
            Ticket(
                id=row["id"],
                team=row["team"],
                subject=row["subject"],
                requester=row["requester"],
                channel=row["channel"],
                customer_tier=row["customer_tier"],
                severity=row["severity"],
                status=row["status"],
                created_at=parse_datetime(row["created_at"]),
                first_responded_at=parse_datetime(row["first_responded_at"])
                if row.get("first_responded_at")
                else None,
                resolved_at=parse_datetime(row["resolved_at"]) if row.get("resolved_at") else None,
                tags=tuple(row.get("tags", [])),
            )
        )

    return tickets


def load_workspace(data_dir: Path | None = None) -> tuple[dict[str, TeamPolicy], list[Ticket]]:
    root = data_dir or default_data_dir()
    return load_team_policies(root / "teams.json"), load_tickets(root / "tickets.json")


def weekday_name_to_index(name: str) -> int:
    normalized = name.strip().lower()
    try:
        from .models import WEEKDAY_INDEX

        return WEEKDAY_INDEX[normalized]
    except KeyError as exc:
        raise ValueError(f"Unknown weekday name: {name!r}") from exc
