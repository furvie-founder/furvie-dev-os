---
name: plan-tasks
description: Break a locked spec into tasks.yaml — small ordered tasks (≤ ~2h) with dependencies, waves, files touched, the ACs each task proves, and a runnable done-when check. Use for the plan stage of feature and bugfix workflows.
---

# Task planner

## Steps

1. Read the locked spec (`intent-specs.md` + `risks.md`, or `bugfix-spec.md`), the locked `tech-design.md` (if any), `grill-log.md`, `project.yaml` (apps, paths, commands) and the real code layout.
2. List the units of work in dependency order. Typical backend-first order:
   schema/migration → domain/repo → commands/queries → endpoint → frontend data layer → screens →
   tests/end-to-end → docs.
3. For each task fill the template (`$KIT/templates/tasks.yaml`):
   - `id` (T-01…), `title` (imperative, one line)
   - `row` — the roadmap row (version id) the task delivers; in a batch of rows every task has
     one (lean-delivery §3), shared groundwork takes the first row that needs it
   - `depends_on` (task ids) — only real dependencies
   - `app` (from `project.yaml > apps`) and `files` (real paths, new or existing)
   - `skill` — the coding skill that matches the work and `project.yaml > stack`, from
     `$KIT/CODING-KIT.md` (e.g. a new table → `typeorm-add-entity`, a new route →
     `nestjs-add-endpoint`, the monorepo → `turborepo-setup`). `none` for docs and config tasks.
     Never invent a skill; if the work needs one that does not exist, say so in the report.
   - `proves` — AC ids this task makes true (can be empty for pure setup)
   - `done_when` — a command or an observable check (e.g. a test command from
     `project.yaml > commands`, or `GET /items/:id returns 404 for another user's item`)
   - `size` — S (<30m), M (<1h), L (<2h). Anything bigger → split.
   - `design_refs` — the `tech-design.md` section numbers this task builds (`["2.1", "4"]`),
     plus any detail file it needs (`"details/env.md"`, or one heading: `"details/env.md#api"`).
     Only these sections reach the builder (lean-delivery §6), so list every one it needs —
     and none it does not. No design → `[]`.
   - `notes` — what the builder needs that the cited sections do not say; never copy spec or
     design text into notes (cite the section in `design_refs` instead, so it is not read twice).
   - `design` — the pictures this task builds from (`design/design.md` rows; the `.crop.png`
     when there is one). Only its own pictures; empty for non-UI tasks.
   - `needs_human` — true if the task needs an account, a secret, a purchase or a decision.
   - `risk`, `model`, `effort` (constitution §12.4):
     `mechanical` (config, rename, copy, docs) → haiku · low ·
     `standard` → sonnet · medium ·
     `risky` (auth, permissions, migrations on existing data, security, payments, concurrency)
     → opus · high. Unsure → `standard`.
   - Cross-iteration dependency: if any task needs code from another unmerged iteration, list it under
     `depends_on_iterations` at the top of `tasks.yaml` and report it — the orchestrator asks the human
     to wait or stack.
4. Compute `wave` per task: wave 1 = no dependencies; wave n = max(wave of deps) + 1.
4b. **Split well** (lean-delivery §2) — one task = one cohesive change with its own runnable
   `done_when`; trivial steps in the same area together (each task costs a build and a
   review — never one task per file or per tiny step); nothing a builder cannot hold in one run (about ≤ 2 h); risky parts in their own
   task; order so each wave unblocks the next.
4c. **Batches** (constitution §12.5) — set `batch` (`B-01`, `B-02`… in build order): small
   `mechanical` tasks of the same wave and app may share a batch when they fit one builder run
   comfortably. Every `standard` and every `risky` task is its own batch. A batch's model and
   effort are the highest of its tasks.
5. Architecture check: every tech-design item has a task that builds it. If a task needs an
   architecture change (constitution §13) that the tech design does not have — or the stage was
   skipped — stop and return `STATUS: spec_gap`. Never plan it silently.
6. Coverage check: every AC appears in at least one task's `proves`; every risk-gate criterion
   that needs work (a test, a limit, a decision) has a task. If not, add a task or return a spec
   gap.
7. If the spec or tech design changes apps, data model, API or infrastructure, add a task "Update
   docs/architecture/" listing the files to change (`overview.md`, `data-model.md`, `api.md`,
   `infrastructure.md`).
8. Add a final task "end-to-end check of all ACs" that QA verify will rely on.

9. Run `python3 -I $KIT/scripts/check-plan.py <iteration folder>` and fix every `PROBLEM`
   line before returning.

## Done when

- Every AC and every tech-design item is covered, every task has a runnable `done_when`, no task is bigger than L, and no
  dependency cycle exists.
- Every task has a `batch`; only `mechanical` tasks share a batch, never across waves or apps; the
  plan follows the split guide.
