from __future__ import annotations

import sys
import unittest
from datetime import datetime, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from caseflow.calendar import add_business_minutes, business_minutes_between
from caseflow.models import BusinessWindow, TeamPolicy


class CalendarTests(unittest.TestCase):
    def setUp(self) -> None:
        self.policy = TeamPolicy(
            name="support",
            business_hours={
                0: BusinessWindow(start=time.fromisoformat("09:00"), end=time.fromisoformat("17:00")),
                1: BusinessWindow(start=time.fromisoformat("09:00"), end=time.fromisoformat("17:00")),
                2: BusinessWindow(start=time.fromisoformat("09:00"), end=time.fromisoformat("17:00")),
                3: BusinessWindow(start=time.fromisoformat("09:00"), end=time.fromisoformat("17:00")),
                4: BusinessWindow(start=time.fromisoformat("09:00"), end=time.fromisoformat("17:00")),
            },
            first_response_minutes={"high": 60},
            resolution_minutes={"high": 240},
        )

    def test_add_business_minutes_skips_evening_and_weekend(self) -> None:
        start = datetime.fromisoformat("2026-04-24T16:30:00+00:00")
        due_at = add_business_minutes(start, 120, self.policy)
        self.assertEqual(due_at.isoformat(), "2026-04-27T10:30:00+00:00")

    def test_business_minutes_between_only_counts_open_hours(self) -> None:
        start = datetime.fromisoformat("2026-04-24T16:00:00+00:00")
        end = datetime.fromisoformat("2026-04-27T10:00:00+00:00")
        self.assertEqual(business_minutes_between(start, end, self.policy), 120)


if __name__ == "__main__":
    unittest.main()
