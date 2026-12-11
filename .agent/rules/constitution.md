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
   file, never re-read what is already in context.
2. Prefer designs that keep server load low (cache, static where possible). Flag any choice that
   adds an always-on process or a paid service.
3. **Track** — every iteration runs as `lite` or `full` (`state.yaml > track`). The orchestrator
   recommends one in the same line that confirms the version id, and the human picks.
   - `lite` — no new or changed tables, no auth/roles/permissions, no payments, no public
     endpoint that takes personal data. Typically UI, copy, config, docs or a small API change.
     Grill: one round, BLOCKERs only. Tech design: SMALL only, never reviewed (anything BIG →
     ask the human to switch to `full`).
   - `full` — everything else. The stages as the workflow lists them.
4. **Scope, not length.** An iteration is kept small by limiting **what it delivers**, never by
   limiting how much is written about it. No document has a line limit, and the spec, design and
   tasks hold every detail and every case the work needs — trimming detail to look small is
   forbidden.
   | Scope limit | `lite` | `full` |
   | --- | --- | --- |
   | outcomes a user or developer can use on their own | 1 | 1 |
   | capabilities | 2 | 4 |
   Apps, AC and task counts are **signals**, not limits: they are reported (`lite` ~1 app,
   ~10 ACs, ~8 tasks · `full` ~3 apps, ~25 ACs, ~15 tasks; shared packages are not apps) so the
   human can see when a "small" iteration is quietly growing. They never stop a stage, never
   split one outcome across iterations, and never mean cutting cases.
   **Checked first at intake, for every input** — typed by the human, a file, or built from the
   roadmap: `write-intake` lists the separate things the input asks for and checks them against
   the scope limits before anything else is written (§8.9).
   **Checked again by a script:** the orchestrator runs
   `python3 -I $KIT/scripts/check-size.py <iteration folder>` after intake, spec, tech design
   and plan (no model tokens). A scope limit crossed → the stage does not pass; the human
   chooses: split (below), or keep it whole with a reason recorded in
   `state.yaml > size_exception`. Signals over their mark → shown at the gate, nothing stops.
   **Split:** the iteration keeps the first slice that delivers something usable on its own;
   the rest becomes new `planned` roadmap rows (same feature → next PATCH ids, e.g.
   `0.1.0-sign-in-google`, `0.1.1-sign-in-magic-link`), each listed in this iteration's
   Out of scope with its new id. Roadmap rows change only with the human's yes (§10.3).
   **Detail files** (optional): long detail that only some tasks need (full variable lists,
   error tables, contracts, setup steps, UI copy) may live in
   `docs/iterations/<version-id>/details/<topic>.md`, linked from its spec or design section and
   reviewed with it. Tasks cite them in `design_refs`, so a builder's brief carries only the
   detail it needs. This is about what each agent reads, not about making documents shorter.
5. **Rounds** — question rounds are the most expensive thing in the kit.
   - Ask every question a stage has in **one** round (up to 8, most important first). A second
     round only for follow-ups the answers raised. After 2 rounds, anything still open goes to
     the gate as a choice: accept as a known risk, or one more round.
   - Grilling and BIG tech-design review: at most 2 rounds (`lite` grill: 1). Only BLOCKER and
     MAJOR findings are asked; MINORs are listed with their recommended answer and the human
     accepts or changes them in one reply at the gate.
   - An answer round or a retry **continues the same agent** (it keeps its context) instead of
     starting a new one. A fresh agent only for a new stage, for independence (griller, qa), or
     when the earlier agent can no longer be reached.
   - Retry after a qa fail: once. A second fail goes to the human.
6. **Briefs** — builder and qa read a brief made by `$KIT/scripts/make-brief.py` (the task or
   batch, its ACs, the spec hand-off and tech-design sections it needs, the human's decisions,
   changes after approval and accepted risks, and the build sections of this constitution),
   not the whole `tasks.yaml`, spec, tech design or this file. When the brief is not enough,
   the agent opens the section it needs — quality first, tokens second. Script warnings
   (missing AC, no `design_refs`) go to the agent's brief as a note.
7. **Short reports, minimal code.**
   - Agent → orchestrator reports (the output contracts) are terse: fragments are fine, at most
     ~15 lines plus any questions, no restating the brief, no pleasantries, no summary of what the files already
     say. Anything the human reads — spec, intake, design, reviews, gate summaries, questions
     — stays in plain, full English (§3.3).
   - Code: write only what the task needs — no speculative helpers, options, abstractions,
     config or comments that repeat the code. Never at the cost of an AC case, an error path,
     input validation or a test the spec or project rules ask for.
8. **What never gets cut:** the detail and cases the work needs (§8.4); every `done_when` run by the builder and re-run by a fresh qa; qa
   and griller independent of the author; every AC checked in verify; risky tasks alone on
   Opus · high; every gate a human yes.
9. **Every iteration is one slice — at intake and on the roadmap.** The scope limits (§8.4) apply
   wherever an iteration is born:
   - **Input for an iteration** (`/run feature`, `/run bugfix`, `/run next`, any `--input`
     file): before intake writes anything, list the separate things asked for. More than the
     scope limits → intake returns a split proposal (first slice now, the rest as new roadmap
     rows) as its first question. Nothing else is written until the human answers.
   - **Roadmap rows:** one row = one usable outcome, about 1–4 capabilities; its Title names
     at most 3 things; Notes carry a size guess (`size: lite|full`). Setup is sliced too
     (monorepo + api, app shells, ui + theme are separate rows).
   - The human can always keep it whole: the reason goes in `state.yaml > size_exception`.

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
   Retry after a qa fail (one retry, §8.5): the same builder continues with qa's full findings;
   raise effort one level, or the model one level (Haiku → Sonnet → Opus) if effort is already
   high. A second fail goes to the human.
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
