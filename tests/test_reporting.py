from __future__ import annotations

import sys
import unittest
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from caseflow.planner import build_queue
from caseflow.reporting import render_team_summary, summarize_by_team
from caseflow.storage import load_workspace


class ReportingTests(unittest.TestCase):
    def test_team_summary_counts_queue_state(self) -> None:
        root = Path(__file__).resolve().parents[1] / "data"
        policies, tickets = load_workspace(root)
        now = datetime.fromisoformat("2026-04-24T12:00:00+00:00")
        queue = build_queue(tickets, policies, now)
        summary = summarize_by_team(queue)

        self.assertEqual(summary["billing"]["open"], 2)
        self.assertEqual(summary["billing"]["breached"], 1)
        self.assertEqual(summary["platform"]["first_response"], 1)
        self.assertEqual(summary["platform"]["resolution"], 1)

        rendered = render_team_summary(summary)
        self.assertIn("billing", rendered)
        self.assertIn("platform", rendered)


if __name__ == "__main__":
    unittest.main()
