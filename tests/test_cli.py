from __future__ import annotations

import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from caseflow.cli import main


class CliTests(unittest.TestCase):
    def _run(self, *args: str) -> str:
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            exit_code = main(list(args))
        self.assertEqual(exit_code, 0)
        return buffer.getvalue()

    def test_queue_command_lists_top_ticket(self) -> None:
        output = self._run("queue", "--now", "2026-04-24T12:00:00+00:00")
        self.assertIn("PLT-0088", output)
        self.assertIn("Production API tokens rejected after rotation", output)

    def test_breaches_command_filters_output(self) -> None:
        output = self._run("breaches", "--now", "2026-04-24T12:00:00+00:00")
        self.assertIn("BIL-1042", output)
        self.assertIn("PLT-0088", output)
        self.assertNotIn("FUL-2201", output)

    def test_summary_command_can_be_filtered(self) -> None:
        output = self._run("summary", "--team", "billing", "--now", "2026-04-24T12:00:00+00:00")
        self.assertIn("billing", output)
        self.assertNotIn("platform", output)


if __name__ == "__main__":
    unittest.main()
