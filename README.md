# CaseFlow

CaseFlow is a command-line tool for support leads who need to track response and
resolution commitments across multiple queues. It combines team business hours,
severity-based targets, and ticket state to show which work needs attention
first.

## Features

- Team-specific business hours and holiday calendars
- Separate first-response and resolution targets by severity
- Queue scoring that favors urgent, aging, and high-tier customer work
- Team summary and breach views for operational reporting
- File-backed data sources that are easy to audit and replace

## Quick Start

Install the package in editable mode:

```bash
python -m pip install -e .
```

Run the queue view against the bundled dataset:

```bash
caseflow queue --now 2026-04-24T12:00:00+00:00
caseflow breaches --team billing --now 2026-04-24T12:00:00+00:00
caseflow summary --now 2026-04-24T12:00:00+00:00
```

If you prefer to run the module directly:

```bash
python -m caseflow.cli queue --now 2026-04-24T12:00:00+00:00
```

Run the test suite from the repository root:

```bash
python -m unittest discover -s tests -v
```

Use an alternate dataset by pointing the CLI at a directory that contains
`teams.json` and `tickets.json`:

```bash
caseflow queue --data-dir ./ops-data --now 2026-04-24T12:00:00+00:00
```

## Repository Layout

```text
caseflow/
  data/                  Default team policies and ticket exports
  docs/                  Architecture and operational notes
  src/caseflow/          Library code and CLI entrypoint
  tests/                 Unit and command-level test coverage
```

## Commands

- `queue`: renders all open work that is still governed by an SLA target
- `breaches`: renders only tickets that have already missed their deadline
- `summary`: shows team-level counts for open, breached, and due-soon work

## Development Notes

Core scheduling and reporting logic use the Python standard library. The default
dataset is small enough to inspect by hand, which makes it practical for
validating rule changes and regression tests.
