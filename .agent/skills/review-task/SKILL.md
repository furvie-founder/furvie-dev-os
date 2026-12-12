---
name: review-task
description: Review one built task or batch before it is marked done — re-run its done-when check, check the diff against the task, the cited acceptance criteria, the constitution and the project rules. Use in the build loop after each Builder run; QA agent only.
---

# QA review (per task)

## Steps

A batch (`B-xx`) is reviewed in one run: steps 2–3 for each task, one review file with a verdict
per task. Each task passes or fails on its own.

1. Read the build brief (`briefs/<id>.md`: task(s), ACs, spec hand-off, tech-design sections,
   constitution build rules) and the project rules — not the whole `tasks.yaml`, spec or tech
   design. Load the coding rules once per batch.
   Check **only the changed files** and the task's or batch's own checks (`done_when`, lint
   and typecheck of the touched app); the full test suite runs once, at verify
   (lean-delivery §7).
2. Look at each task's commit diff (the `commit` in the brief or the builder's report; on a
   retry, all of the task's commits).
3. Check, in this order:
   1. **Done-when** — run it yourself. Fails → MUST-FIX.
   2. **Scope** — diff touches only the task's files/area. Extra changes → MUST-FIX (or ask).
   3. **ACs** — the change actually makes each `proves` AC true, including its error cases.
   4. **Tech design** — tables, fields, modules, endpoints and auth match the locked
      `tech-design.md`. Anything architectural not in it → MUST-FIX (spec gap).
   5. **Rules** — constitution, project rules, and the same coding rules the builder loaded
      (build-task step 1: the task's skill, `typescript-guidelines.md` and the guidelines the
      skill names), including the skill's checklist and "Never" list. Each violation cites the
      rule, e.g. "postgres-typeorm §1.9: load-then-save update".
   6. **Safety** — secrets, auth/ownership checks, input validation, personal data not in the
      spec.
   7. **Tests** — the behaviour the task adds is covered where the project expects tests.
      Minimal code is fine; a missing AC case, error path or test is a MUST-FIX (constitution
      lean-delivery §8).
   8. **Design** (tasks with a `design` list) — by each picture's **Use** in `design/design.md`:
      `exact` → open the picture and a screenshot of the built UI (390 px and 1280 px) and
      compare; a visible difference in layout, spacing, size or words → MUST-FIX. `layout` and
      `reference` → check against the Description text only (structure for `layout`; theme
      fit for `reference`); do not open the picture.
4. Fill `$KIT/templates/task-review.md` → `docs/iterations/<version-id>/task-reviews/<id>.md`
   (`T-01.md` or `B-01.md`, one section per task; on a retry, overwrite it and raise the attempt
   number). Keep it short: verdict, checks run, findings — no restating the task.
5. SHOULD-FIX items (style, small improvements, nice-to-haves that no rule, AC or check
   requires) → append to `docs/iterations/<version-id>/deferred.md` (from
   `$KIT/templates/deferred.md`), not to the return. Never a question.
6. Return `pass` (no MUST-FIX in any task) or `fail` with the failed task ids and the MUST-FIX
   findings only.

## Done when

- Checks were run by you, findings cite a rule/AC/check, file written.
