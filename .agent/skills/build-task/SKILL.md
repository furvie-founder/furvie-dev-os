---
name: build-task
description: Build exactly one task from tasks.yaml — read the cited spec parts and existing code, make the smallest correct change, run the done-when check, and report. Use for every build step; only the Builder agent runs this.
---

# Task builder

## Steps

1. **Load** — your task from `tasks.yaml`, the spec sections for its `proves` ACs, the
   `tech-design.md` items for those ACs (if there is a design), `project.yaml`
   and project rules. Then the coding rules:
   - task has a `skill` → `$KIT/skills/<skill>/SKILL.md`, `$KIT/rules/coding/typescript-guidelines.md`
     and every guideline file the skill names in its "Follows" line;
   - `skill: none` and the task changes code → `typescript-guidelines.md` plus the guidelines
     for the app's `kind` (`nestjs` → `nestjs-guidelines.md`; `nextjs` → `react-`, `nextjs-`,
     `tailwind-` and `ui-guidelines.md`);
   - `skill: none` and only docs or config → no coding rules.
   Follow the skill's steps; its "Never" list is binding.
   **Pictures** — open each file in the task's `design` list once (every Use level), with its
   row and Description in `design/design.md`. Never open other tasks' pictures. If the row has
   an HTML file, read it for exact words, order, spacing and sizes; translate it into theme
   tokens and ui components — never paste its markup, scripts or raw colours.
   **On a retry**, first read qa's review (`task-reviews/<task>.md`) and fix every MUST-FIX it
   lists — nothing else.
2. **Check** — read every file in `files` that already exists. Confirm the task still makes sense
   against the real code. If it does not → `STATUS: spec_gap` or `blocked`, stop.
3. **Plan (short)** — 3–6 lines: what you will change and why. If the plan needs anything not in
   the spec, tech design or task — above all any architecture change (constitution §13) — →
   spec gap, stop.
4. **Build** — smallest change that satisfies the
   task; match existing patterns; no unrelated refactors.
5. **Check** — run `done_when`. Also run the project's lint and typecheck for the touched app if
   `project.yaml > commands` defines them. Fix failures that are inside this task's scope.
6. **Update the task** — in `tasks.yaml`: `status: in_review`, `attempts` + 1.
7. **Commit and push** — one commit on the iteration's branch with this task's code and the
   `tasks.yaml` change: `T-01: <title>` (the task id, e.g. `T-01`) with the iteration id in the body.
   A retry after a QA fail is a new commit `T-01: fix review findings` — never amend. Put the
   commit hash in the task's `commit` field (the last one, on a retry). Then push the branch.
   Never push to `main`, never force-push, never merge.
8. **Report** — the Builder output contract.

## Migrations

- Generate and review migrations with the project's migration tool. Run them only against the local
  dev database. Applying to shared/production happens only in the deploy pipeline.

## Done when

- `done_when` ran and passed, lint/typecheck clean for touched code, commit pushed to the work
  branch, task in `in_review` with its `commit` set.
