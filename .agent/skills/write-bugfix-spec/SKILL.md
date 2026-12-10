---
name: write-bugfix-spec
description: Write a precise, testable bugfix-spec.md — current behaviour with repro steps, expected behaviour, behaviour that must not change, root cause if known, acceptance criteria. Use for the spec stage of the bugfix workflow.
---

# Write bugfix spec

Output: `docs/iterations/<version-id>/bugfix-spec.md` from `$KIT/templates/bugfix-spec.md`.
Start from the approved `intake.md`, and the fixed feature's `iteration.md` and intent specs.
Ask the human for
anything missing from the repro — never guess steps.

## Sections


Use `$KIT/templates/bugfix-spec.md`:
- **Current behaviour** — exact steps to reproduce, what happens, evidence (log, screenshot).
- **Expected behaviour** — what should happen instead.
- **Unchanged behaviour** — what must keep working (guards against fixing one thing and
  breaking another).
- **Root cause** — if known; otherwise "to find in task 1".
- **Acceptance criteria** `AC-01…` — at least: the repro now gives the expected result, plus one check per
  unchanged behaviour.


## Versioning

- First complete draft is `v1`. The spec-griller's accepted answers produce `v2`, `v3`…; bump the
  version line at the top each time.
- After the grill-spec gate passes, set `Status: LOCKED` with the date. From then on changes go only
  under `## Changes after approval`.

## Done when

- Repro steps are exact enough for someone else to follow.
- Every unchanged behaviour has its own acceptance criterion.
- Every AC names how it will be checked.
