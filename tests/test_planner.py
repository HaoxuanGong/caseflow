from __future__ import annotations

import sys
import unittest
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from caseflow.planner import build_queue
from caseflow.storage import load_workspace


class PlannerTests(unittest.TestCase):
    def setUp(self) -> None:
        root = Path(__file__).resolve().parents[1] / "data"
        self.policies, self.tickets = load_workspace(root)
        self.now = datetime.fromisoformat("2026-04-24T12:00:00+00:00")

    def test_queue_excludes_waiting_and_resolved_tickets(self) -> None:
        queue = build_queue(self.tickets, self.policies, self.now)
        ids = [item.ticket.id for item in queue]
        self.assertNotIn("BIL-1031", ids)
        self.assertNotIn("FUL-2190", ids)

    def test_platform_incident_rises_to_the_top(self) -> None:
        queue = build_queue(self.tickets, self.policies, self.now)
        self.assertEqual(queue[0].ticket.id, "PLT-0088")
        self.assertEqual(queue[0].risk, "breached")
        self.assertEqual(queue[0].deadline_type, "first_response")

    def test_active_ticket_switches_to_resolution_deadline(self) -> None:
        queue = build_queue(self.tickets, self.policies, self.now)
        target = next(item for item in queue if item.ticket.id == "FUL-2201")
        self.assertEqual(target.deadline_type, "resolution")
        self.assertEqual(target.due_at.isoformat(), "2026-04-28T08:00:00+00:00")


if __name__ == "__main__":
    unittest.main()
