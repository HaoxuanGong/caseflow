# CaseFlow

CaseFlow is a small Python codebase for planning a customer-support queue around
team business hours and SLA targets. It is intentionally compact, but it follows
normal production-style boundaries:

- JSON-backed configuration and fixture data
- Domain models for tickets and team policies
- Business-hours calculations shared across the planner
- Queue scoring and reporting layers
- A CLI that exercises the public workflow

## Why this repo feels realistic

The repo models a normal internal operations tool: teams own different queues,
each team has different response and resolution targets, and the planner has to
combine policy data, business-hours logic, and ticket state to decide what needs
attention first.

The code is useful for feature work, bug fixes, and refactors because behavior is
split across multiple modules instead of living in a single script.

## Quick Start

Create an editable install if you want the CLI on your path:

```bash
python -m pip install -e .
```

Or run tests directly from the repo root:

```bash
python -m unittest discover -s tests -v
```

Example CLI usage after installation:

```bash
python -m caseflow.cli queue --now 2026-04-24T12:00:00+00:00
python -m caseflow.cli breaches --team billing
python -m caseflow.cli summary
```

## Repository Layout

```text
caseflow/
  data/                  Sample team policies and ticket fixtures
  src/caseflow/          Library code and CLI entrypoint
  tests/                 Fast unit and integration-style tests
```

## Main Concepts

- `Ticket`: a support case with lifecycle timestamps
- `TeamPolicy`: business hours plus SLA targets for a queue owner
- `Planner`: computes the active deadline for each ticket and sorts work
- `Reporting`: turns planned tickets into CLI-friendly tables and summaries

## Development Notes

The project uses only the Python standard library so it can run in constrained
or offline environments.
