from __future__ import annotations

from collections import defaultdict

from .models import PlannedTicket


def _format_minutes(value: int) -> str:
    return f"{value}m"


def render_queue(planned_tickets: list[PlannedTicket]) -> str:
    if not planned_tickets:
        return "No tickets currently require attention."

    lines = [
        "ticket     team         deadline        risk      remaining  score  subject",
        "---------  -----------  --------------  --------  ---------  -----  -------",
    ]

    for item in planned_tickets:
        lines.append(
            f"{item.ticket.id:<9}  "
            f"{item.ticket.team:<11}  "
            f"{item.deadline_type:<14}  "
            f"{item.risk:<8}  "
            f"{_format_minutes(item.remaining_business_minutes):>9}  "
            f"{item.score:>5}  "
            f"{item.ticket.subject}"
        )

    return "\n".join(lines)


def summarize_by_team(planned_tickets: list[PlannedTicket]) -> dict[str, dict[str, int]]:
    summary: dict[str, dict[str, int]] = defaultdict(
        lambda: {"open": 0, "breached": 0, "due_soon": 0, "first_response": 0, "resolution": 0}
    )

    for item in planned_tickets:
        team_summary = summary[item.ticket.team]
        team_summary["open"] += 1
        team_summary[item.deadline_type] += 1
        if item.risk == "breached":
            team_summary["breached"] += 1
        elif item.risk == "due_soon":
            team_summary["due_soon"] += 1

    return dict(summary)


def render_team_summary(summary: dict[str, dict[str, int]]) -> str:
    if not summary:
        return "No queue activity."

    lines = [
        "team         open  breached  due_soon  first_response  resolution",
        "-----------  ----  --------  --------  --------------  ----------",
    ]

    for team in sorted(summary):
        row = summary[team]
        lines.append(
            f"{team:<11}  "
            f"{row['open']:>4}  "
            f"{row['breached']:>8}  "
            f"{row['due_soon']:>8}  "
            f"{row['first_response']:>14}  "
            f"{row['resolution']:>10}"
        )

    return "\n".join(lines)
