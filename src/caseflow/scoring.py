from __future__ import annotations

from .models import Ticket

SEVERITY_BASE = {
    "critical": 100,
    "high": 70,
    "medium": 40,
    "low": 15,
}

TIER_BONUS = {
    "enterprise": 20,
    "premium": 10,
    "standard": 0,
}

CHANNEL_BONUS = {
    "phone": 8,
    "chat": 5,
    "email": 0,
}

DEADLINE_BONUS = {
    "first_response": 8,
    "resolution": 0,
}


def risk_level(remaining_business_minutes: int) -> str:
    if remaining_business_minutes < 0:
        return "breached"
    if remaining_business_minutes <= 60:
        return "due_soon"
    return "on_track"


def queue_score(
    ticket: Ticket,
    deadline_type: str,
    remaining_business_minutes: int,
    business_age_minutes: int,
) -> int:
    score = 0
    score += SEVERITY_BASE[ticket.severity.lower()]
    score += TIER_BONUS[ticket.customer_tier.lower()]
    score += CHANNEL_BONUS.get(ticket.channel.lower(), 0)
    score += DEADLINE_BONUS[deadline_type]
    score += min(business_age_minutes // 60, 24)

    if remaining_business_minutes < 0:
        score += 55 + min(abs(remaining_business_minutes) // 30, 25)
    elif remaining_business_minutes <= 60:
        score += 25
    elif remaining_business_minutes <= 180:
        score += 10

    return score
