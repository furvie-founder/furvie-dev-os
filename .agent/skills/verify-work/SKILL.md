---
name: verify-work
description: Verify a whole iteration at the end — every acceptance criterion and every risk-gate criterion checked against the running system, all tasks done, nothing out of scope, known risks listed — and write verification.md with a short retro and a docs check. Use for the verify stage; QA agent only.
---

# QA verify (whole iteration)

## Steps

1. Read the locked spec (`intent-specs.md` + `risks.md`, or `bugfix-spec.md`, incl. `Changes after approval`), `tasks.yaml`, and all `task-reviews/*.md` (per task or per batch).
2. Confirm every task is `done`. Any not done → fail, list them.
3. For **each AC**: run or observe its check on the running local system (or test suite). Record
   `AC-n: pass | fail | not checkable (why)`. "Not checkable" is a fail unless the human accepts it.
4. For **each risk gate** in `risks.md` (feature): check every gate criterion yes/no, with
   evidence. Any ✗ → fail. A "decision required" gate is ✓ only if the decision is recorded.
5. Run the project's full test, lint and typecheck commands from `project.yaml > commands`.
6. Scan the total diff for this iteration: anything not traceable to a task → flag. If there is
   a tech design, the built data, modules and endpoints match it; architecture changes with no
   tech design → fail.
7. Fill `$KIT/templates/verification.md` → `docs/iterations/<version-id>/verification.md`:
   - AC results table (per row in a batch of rows, lean-delivery §3), risk-gate table, checks
     run, the count and path of `deferred.md` items, known risks carried forward.
   - **Retro** — 3 lines: what went well, what slowed us, one change to the workflow or skills.
   - **Docs check** — if the iteration changed how the system is built, `docs/architecture/` is
     updated to match (a task in the plan does this). Missing update → fail.
8. Return `pass` only if every AC passes, every risk gate is ✓, all checks are green and the docs
   check passes.

## Done when

- `verification.md` written, every AC has a recorded result from a check you ran.
