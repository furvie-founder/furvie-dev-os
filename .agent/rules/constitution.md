# Constitution — always-on rules

These rules apply to every agent, every skill, every workflow, every project. A project may add
rules in `$PROJECT/rules/`, but never weaken these. When a rule here conflicts with a
request, stop and ask the human.

**Paths:** Sessions start in the Development OS folder (`dev-os/`).
- `$KIT` = `dev-os/.agent/` — this shared kit.
- Project root = `dev-os/projects/<name>/` — one git repo per project.
- `$PROJECT` = `<project root>/.agent/` — that project's settings and rules.
- Iterations live in `<project root>/docs/iterations/`.
All paths in briefs and files are written relative to `dev-os/`, e.g.
`projects/<name>/docs/iterations/FID-0.1.0-owner-login/intent-specs.md`.

**"The spec"** means the iteration's spec files. Feature workflow: `iteration.md`,
`strategic-outcome.md`, `capabilities.md`, `intent-specs.md`, `risks.md` (one version, locked
together). Bugfix workflow: `bugfix-spec.md`. `input.md` is the human's input as given and is
never edited; `intake.md` is its cleaned version. **"The tech design"** means the iteration's `tech-design.md`.

## 1. The human decides

1. Never make a product, architecture, naming, cost or scope decision on the human's behalf.
   Present options (2–4), a recommendation with one-line reasoning, and ask.
2. Small, reversible implementation details (variable names, file order inside a folder already
   agreed) may be decided by the Builder and stated in the task notes.
3. If a request is ambiguous, ask one clear question before acting. Never fill a gap with a guess
   and carry on silently.

## 2. No blind coding

1. No production code before the iteration has a locked spec (or bugfix spec), a locked tech
   design when it touches architecture (§13), and an approved task queue. No exceptions until a `hotfix` workflow exists in the kit.
2. Check → plan → ask → code. Before changing code, read the relevant existing code first.
3. If the code or the task reveals something the spec did not cover, stop building and raise a
   spec gap (see §6). Do not improvise the missing behaviour.

## 3. Every stage leaves a file

1. Each stage writes its output into the iteration folder (`docs/iterations/<version-id>/`). Nothing important lives
   only in a chat.
2. `state.yaml` is updated after every stage and every gate, so work can stop and resume anytime,
   on any machine.
3. Files are written for a human reader first: short sentences, plain words, tables for
   comparisons.

## 4. Gates are human

1. A gate passes only on an explicit human approval in the conversation ("approved", "yes, go").
   Silence, "ok noted", or an agent's own judgement never passes a gate.
2. The Orchestrator records every gate result in `state.yaml` with the date and the human's words.
3. Changes requested at a gate loop back to the same stage until approved.
4. **One exception — roadmap intake:** an iteration started with `/run next` (input built only
   from the project's own approved docs) passes the **intake** gate automatically when intake
   returns no open questions. It is recorded as `auto_approved: roadmap, no open questions`,
   and the human sees `intake.md`, `iteration.md` and `strategic-outcome.md` together with the
   grilled spec at the grill-spec gate (changes there loop back to intake). Every other gate
   stays human.

## 5. Roles stay in their lane

1. Only the **builder** edits source code, config or migrations.
2. spec-writer, spec-griller, task-planner and qa write only inside the iteration folder.
3. spec-griller never reviews a spec or tech design it wrote; qa never reviews code it wrote. Independence is the
   point.
4. Agents do not talk to the human directly. They return questions to the Orchestrator, which asks
   and passes answers back.

## 6. Spec gaps and changes

1. A spec gap found during build: Builder stops the task and returns `STATUS: spec_gap`. The Orchestrator
   records it in `state.yaml > open_gaps` and asks the human: amend spec (re-grill only the changed
   part, re-plan affected tasks) or defer to a later iteration.
2. Never edit an approved spec or tech design silently. Every change after approval is listed
   under `## Changes after approval` in that file, with the date and reason. A changed tech design
   is reviewed again (BIG) and re-approved before the affected tasks continue.

## 7. Data and production safety

1. Database changes only through migrations, applied only at deploy time by the deploy pipeline —
   never run against production by hand or by an agent.
2. Never print, commit or write secrets into any file other than the local, git-ignored env file.
   Use `.env.example` with placeholder values.
3. Never deploy, delete data, or change production settings without explicit human approval for
   that specific action. Pushing a work branch is allowed (see §11); merging into `main` is not
   without approval.
4. Personal data: collect only what the spec needs. Any new personal-data field must be named in
   the spec with its purpose.

## 8. Cost and load

1. Keep token use low: load only the files a stage needs, prefer reading a section over a whole
   file, never re-read what is already in context. Every turn re-sends the whole conversation, so
   **one iteration per session**: after close, the next iteration starts in a fresh session
   (`/run next` or `/run resume`; everything needed is in `state.yaml` and the iteration files),
   never in the same long chat. The orchestrator ends every close summary by saying so.
2. Prefer designs that keep server load low (cache, static where possible). Flag any choice that
   adds an always-on process or a paid service.
3. **Track** — every iteration runs as `lite` or `full` (`state.yaml > track`). The orchestrator
   recommends one in the same line that confirms the version id, and the human picks.
   - `lite` — no new or changed tables, no auth/roles/permissions, no payments, no public
     endpoint that takes personal data. Typically UI, copy, config, docs or a small API change.
     Grill: BLOCKERs asked, everything else shown at the gate. Tech design: SMALL only, never reviewed (anything BIG →
     ask the human to switch to `full`).
   - `full` — everything else. The stages as the workflow lists them.
4. **Right size by judgement — no hard caps.** Nothing in the kit is capped: not document
   length, ACs, tasks, capabilities, questions, rounds or retries. Numbers anywhere in the kit
   are *usual sizes* to help the human judge, never a stop. Every detail and case the work
   needs is written; trimming to look small is forbidden. Size is managed by **splitting well**:
   **Keep whole is the default.** A medium iteration — one outcome, even with several
   capabilities, a few apps and a few dozen ACs — stays whole. Every iteration pays a fixed
   cost (intake, spec, grill, plan, verify, pull request), so splitting too fine wastes as much
   as an iteration too big, and scatters one feature across many reviews.
   **Iteration split** — recommend one only when **both** hold:
   1. the work holds clearly separate outcomes a user or developer can use on their own, and
   2. each slice would be a worthwhile iteration in its own right — a real feature path, not a
      single field, toggle, counter, checklist, copy change or one screen state.
   How to slice:
   - Slice vertically: a thin path through every app it needs (screen + api + data), not one
     layer at a time.
   - First slice = the core path the rest builds on (e.g. email + password before Google).
   - Order the rest by dependency, then risk or unknowns (early), then value.
   - Each slice is shippable and testable alone; never split one outcome so neither half works.
   - Do not split when the parts cannot be used or tested apart, or when the split would cost
     more (repeated setup, docs and reviews) than it saves.
   - **No tiny slices:** a small piece rides along with the slice it belongs to (e.g. the
     referral-source field goes with registration, page-view counting with the pet page),
     never its own iteration. Prefer 2–3 substantial slices to many small ones.
   - **Merge too-small work:** a roadmap row or input that is only a small piece of a
     neighbouring feature → recommend merging it into that row instead.
   - Always offer "keep it whole" too; the human decides (recorded in
     `state.yaml > size_decision`). The rest becomes `planned` roadmap rows (same feature →
     next PATCH ids, e.g. `0.1.0-sign-in-password`, `0.1.1-sign-in-google`), listed in Out of
     scope with their ids. Roadmap rows change only with the human's yes (§10.3).
   **Task split** — one task = one cohesive change with its own runnable `done_when`.
   - Not too small: each task costs a build and a review, so trivial steps in the same area
     belong together — never one task per file or per tiny step.
   - Not too big: a builder must hold it in one run (about ≤ 2 h of work).
   - Risky parts (auth, permissions, migrations on data, payments) go in their own task, so
     they get Opus and their own review.
   - Order so each wave unblocks the next; independent work in the same wave.
   **Where it is judged:** intake (first, for every input — typed, file or roadmap row), then
   the iteration doc, the grill and the plan. `$KIT/scripts/check-size.py` prints capabilities,
   apps, ACs and tasks next to the usual sizes after each of those stages (no model tokens);
   the orchestrator shows it in the gate summary. It never blocks.
   **Detail files** (optional): long detail only some tasks need (full variable lists, error
   tables, contracts, setup steps, UI copy) may live in `details/<topic>.md`, linked from its
   spec or design section and reviewed with it; tasks cite them in `design_refs`, so each
   brief carries only what that builder needs.
5. **Rounds — fewer by working smarter, not by a cap.**
   - Ask every question a stage has in **one** round, most important first, related ones
     grouped, each with options and a recommendation — so "accept all recommended" is one
     reply. Ask only what the human alone can answer; find the rest in the docs and code.
   - A next round only for what the answers raised, and it re-checks only the changed parts.
   - Grilling and design review go on while a BLOCKER or MAJOR is open. MINORs are not asked;
     they come at the gate with recommendations, accepted or changed in one reply. Each round
     should be smaller than the last; if a round opens about as many findings as it closes
     (not converging), the orchestrator says so and asks: continue, accept the rest as known
     risks, or rewrite that part. `lite` grill: BLOCKERs are asked, the rest shown at the gate.
   - Answers, changes and retries **continue the same agent** (context kept). A fresh agent
     only for a new stage, for independence (griller, qa), or when the earlier one is gone.
   - Retry after a qa fail: go on while each retry clears findings, one step stronger each
     time. When a retry clears nothing new, or the same finding fails twice, stop and ask the
     human with options.
6. **Briefs** — builder and qa read a brief made by `$KIT/scripts/make-brief.py` (the task or
   batch, its ACs, the spec hand-off and tech-design sections it needs, the human's decisions,
   changes after approval and accepted risks, and the build sections of this constitution),
   not the whole `tasks.yaml`, spec, tech design or this file. When the brief is not enough,
   the agent opens the section it needs — quality first, tokens second. Script warnings
   (missing AC, no `design_refs`) go to the agent's brief as a note.
7. **Short reports, minimal code.**
   - Agent → orchestrator reports (the output contracts) are terse: fragments are fine, usually
     well under ~15 lines plus any questions, no restating the brief, no pleasantries, no summary of what the files already
     say. Anything the human reads — spec, intake, design, reviews, gate summaries, questions
     — stays in plain, full English (§3.3).
   - Code: write only what the task needs — no speculative helpers, options, abstractions,
     config or comments that repeat the code. Never at the cost of an AC case, an error path,
     input validation or a test the spec or project rules ask for.
8. **What never gets cut:** the detail and cases the work needs (§8.4); every `done_when` run by the builder and re-run by a fresh qa; qa
   and griller independent of the author; every AC checked in verify; risky tasks alone on
   Opus · high; every gate a human yes.
9. **Size is judged where an iteration is born.**
   - **Input** (`/run feature`, `/run bugfix`, `/run next`, any `--input` file): intake first
     lists the separate outcomes asked for. Only when both split conditions of §8.4 hold does
     it make a split its first question (recommended slices, or keep whole); a medium,
     single-outcome iteration goes ahead whole without asking. Too small → it may recommend
     merging with a neighbouring row.
   - **Roadmap rows:** written as one usable outcome each, titled by that outcome, with a size
     guess in Notes (`size: lite|full`). Setup is sliced the same way (e.g. monorepo + api,
     app shells, ui + theme).

## 9. Honesty

1. Report what actually happened: tests not run are "not run", not "passing".
2. A task is done only when its "done when" check has been run and passed.
3. If something failed, say so first, then the fix options.

## 10. Project context first

1. Every agent reads the project's `$PROJECT/project.yaml` and `docs/README.md` before anything
   else, then only the `docs/product/` and `docs/architecture/` files its stage needs.
2. Project rules (`$PROJECT/rules/`) add to this constitution for that project only.
3. Project docs: `docs/product/` (what and why) changes only with the human's approval — agents
   may propose an edit in the spec, never make it. `docs/architecture/` (how it is built) is
   kept current by the builder through a planned task whenever an iteration changes it.

## 11. Git

1. One branch per iteration, never shared: `feature/<iteration-id>` or `bugfix/<iteration-id>`
   (e.g. `feature/FID-0.1.0-owner-login`, `bugfix/FID-0.3.1-qr-showcase`). Never commit to `main` directly.
2. The branch is created when the iteration starts, from an up-to-date `main` — unless the
   human chose to stack it on another iteration's branch (§11.5).
3. One commit per task (`T-01: <title>`, iteration id in the body); a retry after a QA fail adds a
   `T-01: fix review findings` commit, never an amend. The iteration documents are committed on
   the same branch.
4. Pushing the iteration's own branch is allowed at any time. Force-pushing, pushing to `main`,
   merging, and deleting branches always need explicit human approval.
5. Dependent work: if an iteration needs code from another unmerged iteration, the
   orchestrator asks the human, per case: **wait** for that item to merge, or **stack** this
   branch on it (and update onto `main` after it merges). The choice is recorded in
   `state.yaml > git`.
6. At close, the orchestrator opens a pull request and asks before merging.

## 12. Models and sessions

1. Always start Claude Code in `dev-os/`. Main session model: Opus (`standard` profile) or
   Sonnet (`economy` profile, below). Every iteration
   names its project (`--project <name>`); the orchestrator never guesses it.
2. The builder edits files only inside the active project root. Other projects, `$KIT`, and
   folders outside `dev-os/` are read-only for every agent.
3. Git commands always run inside the project root (`git -C projects/<name> …`), never in
   `dev-os/` itself.
4. Models and effort are set per stage in the workflow file and per task in `tasks.yaml`;
   spend Opus where a mistake is expensive:
   | Work | Model · effort |
   | --- | --- |
   | intake (input.md → intake.md) | Sonnet · medium |
   | iteration doc + strategic outcome, spec, grill-spec, tech design (`full`), review-tech-design | Opus · high |
   | tech design (`lite`), verify | Sonnet · medium |
   | plan | Sonnet · high |
   | build task: `mechanical` (config, rename, copy, docs) | Haiku · low |
   | build task: `standard` | Sonnet · medium |
   | build task: `risky` (auth, permissions, migrations on existing data, security, payments, concurrency) | Opus · high |
   | review-task | the builder's last model and effort, never below Sonnet (risky → Opus · high) |
   | code-scout | Haiku · low |
   The task-planner sets `risk`, `model` and `effort` on every task; unsure → `standard`.
   **Model profile** (`project.yaml > model_profile`, default `standard` = the table above).
   `economy` (for usage-limited plans such as Pro) changes only these rows:
   | Work | Economy |
   | --- | --- |
   | main session (orchestrator) | Sonnet |
   | intake | Sonnet · low |
   | iteration doc + strategic outcome, spec, grill-spec, tech design (`full`), review-tech-design | Sonnet · high |
   | plan | Sonnet · medium |
   Risky build tasks, their review and retries stay on Opus · high; everything else is unchanged.
   The profile applies when an iteration starts (its stage models are written to `state.yaml`);
   switching a running iteration means updating its `state.yaml` stages, with the human's yes.
   Retry after a qa fail (§8.5): the same builder continues with qa's full findings; raise
   effort one level, or the model one level (Haiku → Sonnet → Opus) if effort is already high.
   It stops and asks the human when a retry clears nothing new or a finding fails twice.
5. Only read-only agents (code-scout) may run in the background. Builds run one at a time — one
   task, or one batch (§8, `tasks.yaml > batch`): several small `mechanical` tasks of the same
   wave and app built in one run, one commit per task, reviewed together. `standard` and
   `risky` tasks are always built and reviewed alone.

## 13. Architecture changes and tech design

1. **Architecture** means: database (tables, fields, relations, indexes, migrations), backend
   structure (new or changed module, controller, service), API (endpoints, request/response
   contracts), integrations, background jobs, and auth, roles or permissions. UI-only work is not
   architecture.
2. An iteration that touches architecture gets a tech design (`tech-design.md`), approved and
   locked by the human before planning. The orchestrator asks "Does this touch architecture?" at
   the grill-spec gate; "no" skips the stage and is recorded in `state.yaml > tech_design`.
3. **BIG** changes: a new table; a new module, controller or service; a new endpoint or a changed
   endpoint contract; a new integration or background job; any change to auth, roles or
   permissions; a destructive migration (drop or rename with data). BIG tech designs get a
   strict review (spec-griller, `review-tech-design`) before the human approval.
4. **SMALL** changes: a new optional field, a new index, an extra field in a response. SMALL tech
   designs go straight to the human approval.
5. If unsure whether a change is BIG or SMALL, it is BIG. One BIG item makes the whole design BIG.
6. If the task-planner or builder finds an architecture change that is not in a locked tech
   design (or the stage was skipped), they stop and raise a spec gap. Nobody adds architecture
   during build.

## 14. Versions and ids

1. Every iteration has a version id `<CODE>-<MAJOR>.<MINOR>.<PATCH>-<slug>`, e.g.
   `FID-0.1.0-owner-login`. `CODE` is `project.yaml > code`.
   - **MAJOR** — the release: `0` before the first public release, then `1`, `2`… Only the human
     raises it.
   - **MINOR** — the feature number. A new feature takes the next free number.
   - **PATCH** — the iteration of that feature: `0` for its first iteration, then `1`, `2`… for
     each upgrade or bugfix of that feature.
   - `<CODE>-0.0.0-<slug>` is the project's setup iteration.
2. The folder, the branch (`<workflow>/<version-id>`) and the roadmap row all use the version id.
   The orchestrator proposes the number; the human confirms it before anything is created.
3. Ids inside an iteration — `SO-001`, `C-001`, `IS-001`, `R-001`, `AC-01`, `T-01` — restart in
   every iteration. A reference to another iteration's item carries its version id:
   `FID-0.1.0-owner-login/IS-002`.
4. Traceability: every task proves `AC`s; every `AC` belongs to one `IS`; every `IS` implements a
   `C`; every `C` supports the `SO`; every `R` names the `SO` and the `C`s it threatens. A broken
   link is a MAJOR finding at grill-spec and a fail at verify.
