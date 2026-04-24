from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

from .planner import build_queue, find_breaches
from .reporting import render_queue, render_team_summary, summarize_by_team
from .storage import load_workspace


def _parse_now(value: str | None) -> datetime:
    if value is None:
        return datetime.now(timezone.utc)

    moment = datetime.fromisoformat(value)
    if moment.tzinfo is None:
        raise argparse.ArgumentTypeError("Expected timezone-aware ISO timestamp for --now")
    return moment.astimezone(timezone.utc)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="caseflow")
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=None,
        help="Directory containing teams.json and tickets.json",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    queue_parser = subparsers.add_parser("queue", help="Render the active support queue")
    queue_parser.add_argument("--now", default=None, help="Timezone-aware ISO timestamp")
    queue_parser.add_argument("--team", default=None, help="Filter the queue to a single team")

    breaches_parser = subparsers.add_parser("breaches", help="List only breached tickets")
    breaches_parser.add_argument("--now", default=None, help="Timezone-aware ISO timestamp")
    breaches_parser.add_argument("--team", default=None, help="Filter the queue to a single team")

    summary_parser = subparsers.add_parser("summary", help="Print team-level SLA summary")
    summary_parser.add_argument("--now", default=None, help="Timezone-aware ISO timestamp")
    summary_parser.add_argument("--team", default=None, help="Filter the queue to a single team")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    now = _parse_now(args.now)
    policies, tickets = load_workspace(args.data_dir)
    planned_tickets = build_queue(tickets, policies, now, team=args.team)

    if args.command == "queue":
        print(render_queue(planned_tickets))
        return 0

    if args.command == "breaches":
        print(render_queue(find_breaches(planned_tickets)))
        return 0

    if args.command == "summary":
        print(render_team_summary(summarize_by_team(planned_tickets)))
        return 0

    parser.error(f"Unknown command {args.command!r}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
