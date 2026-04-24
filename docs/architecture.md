# System Overview

CaseFlow follows a simple read-plan-render flow.

## Data Sources

`caseflow.storage` reads policy and ticket data from `data/teams.json` and
`data/tickets.json`, then converts plain dictionaries into typed domain objects.

## Domain Model

`caseflow.models` defines the shared shapes used throughout the package:

- `Ticket` describes support work and its lifecycle timestamps.
- `TeamPolicy` describes queue-specific business hours and SLA targets.
- `PlannedTicket` is the planner output used by reporting and the CLI.

## Scheduling

`caseflow.calendar` owns all business-hours math. This keeps the tricky date
logic in one place so the planner does not need to know how weekends or closed
days are skipped.

## Queue Planning

`caseflow.planner` decides which deadline is active for each ticket:

- tickets with no first response use the first-response SLA
- tickets with a first response but no resolution use the resolution SLA
- waiting and resolved tickets are excluded from the live queue

After computing the deadline, the planner calculates remaining business time and
hands the ticket to the scoring layer.

## Prioritization and Reporting

`caseflow.scoring` applies a stable heuristic based on severity, customer tier,
channel, queue age, and deadline pressure.

`caseflow.reporting` turns planned tickets into simple text tables for the CLI.

## Command Surface

`caseflow.cli` exposes three entrypoints:

- `queue`: show active tickets in queue order
- `breaches`: show only tickets that have already missed SLA
- `summary`: show team-level counts for open and at-risk work

The CLI accepts a `--data-dir` override so operations teams can run the same
commands against exported data snapshots without changing application code.
