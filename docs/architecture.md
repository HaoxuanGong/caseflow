# Architecture Notes

CaseFlow is organized around a straightforward read-plan-render flow.

## Data Loading

`caseflow.storage` reads fixture data from `data/teams.json` and
`data/tickets.json`, then converts plain dictionaries into typed domain objects.

## Domain Model

`caseflow.models` defines the shared shapes used across the project:

- `Ticket` describes support work and its lifecycle timestamps.
- `TeamPolicy` describes queue-specific business hours and SLA targets.
- `PlannedTicket` is the planner output used by reporting and the CLI.

## SLA Calculation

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

## CLI Surface

`caseflow.cli` exposes three entrypoints:

- `queue`: show active tickets in queue order
- `breaches`: show only tickets that have already missed SLA
- `summary`: show team-level counts for open and at-risk work
