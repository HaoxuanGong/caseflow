from __future__ import annotations

from datetime import datetime

from .calendar import add_business_minutes, business_minutes_between
from .models import PlannedTicket, TeamPolicy, Ticket
from .scoring import queue_score, risk_level


def plan_ticket(ticket: Ticket, policy: TeamPolicy, now: datetime) -> PlannedTicket | None:
    deadline_type = ticket.deadline_type
    if deadline_type is None:
        return None

    target_minutes = policy.target_minutes(ticket.severity, deadline_type)
    due_at = add_business_minutes(ticket.created_at, target_minutes, policy)
    remaining = business_minutes_between(now, due_at, policy)
    age = max(0, business_minutes_between(ticket.created_at, now, policy))

    return PlannedTicket(
        ticket=ticket,
        deadline_type=deadline_type,
        due_at=due_at,
        remaining_business_minutes=remaining,
        business_age_minutes=age,
        risk=risk_level(remaining),
        score=queue_score(ticket, deadline_type, remaining, age),
    )


def build_queue(
    tickets: list[Ticket],
    policies: dict[str, TeamPolicy],
    now: datetime,
    team: str | None = None,
) -> list[PlannedTicket]:
    planned: list[PlannedTicket] = []

    for ticket in tickets:
        if team is not None and ticket.team != team:
            continue

        policy = policies[ticket.team]
        item = plan_ticket(ticket, policy, now)
        if item is not None:
            planned.append(item)

    return sorted(
        planned,
        key=lambda item: (
            -item.score,
            item.due_at,
            item.ticket.created_at,
            item.ticket.id,
        ),
    )


def find_breaches(planned_tickets: list[PlannedTicket]) -> list[PlannedTicket]:
    return [item for item in planned_tickets if item.risk == "breached"]
