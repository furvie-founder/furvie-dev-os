---
name: build-task
description: Build one task or one batch from its brief — read the brief and the existing code, make the smallest correct change, run the done-when check, and report. Use for every build step; only the Builder agent runs this.
---

# Task builder

A **batch** (brief `B-xx`) is several tasks built in one run: do steps 2–7 for each task in
order, one commit per task. Load the coding rules (step 1) once for the whole batch.

## Steps

1. **Load** — your brief (`briefs/<id>.md`: task(s), ACs, spec hand-off, tech-design sections,
   constitution build rules), `project.yaml` and project rules. Not the whole `tasks.yaml`,
   spec, tech design or constitution (lean-delivery §6). Then the coding rules:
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
   **On a retry** you are continued with qa's findings (context kept): fix every MUST-FIX it
   lists, in the failed tasks only — nothing else, and re-read nothing but the files you fix.
2. **Check** — use the brief's code map (lean-delivery §6) to go straight to the files and the
   existing patterns to copy; do not explore beyond it unless it is missing something. Read
   every file in `files` that already exists. Confirm the task still makes sense
   against the real code. If it does not → `STATUS: spec_gap` or `blocked`, stop.
3. **Plan (short)** — 3–6 lines: what you will change and why. If the plan needs anything not in
   the spec, tech design or task — above all any architecture change (constitution §13) — →
   spec gap, stop.
4. **Build** — smallest change that satisfies the
   task; match existing patterns; no unrelated refactors, no speculative code (constitution
   lean-delivery §8) — but every AC case, error path, validation and test the task needs.
5. **Check** — run `done_when`. Also run the project's lint and typecheck for the touched app if
   `project.yaml > commands` defines them. Fix failures that are inside this task's scope.
6. **Update the task** — in `tasks.yaml`: `status: in_review`, `attempts` + 1.
7. **Commit and push** — one command does it:
   `python3 -I .agent/scripts/devos.py commit-task <version-id> T-01 "<title>" <files you changed>`
   (add `--fix` for a retry after a QA fail → `T-01: fix review findings`; never amend). It
   commits those files plus `tasks.yaml` on the work branch with the iteration id in the body,
   never stages env files, pushes the branch and writes the hash into the task's `commit` field.
   A `REFUSED` line → report it, don't work around it. Never push to `main`, never force-push,
   never merge.
8. **Report** — the Builder output contract.

## Migrations

- Generate and review migrations with the project's migration tool. Run them only against the local
  dev database. Applying to shared/production happens only in the deploy pipeline.

## Done when

- `done_when` ran and passed, lint/typecheck clean for touched code, commit pushed to the work
  branch, task in `in_review` with its `commit` set.
