# Lean delivery — always-on rules for speed, tokens and fewer rounds

Applies to every project the kit serves, with the constitution. The orchestrator reads this
file at the start of every run (`run` skill); agents follow the parts their skills point to.
The goal: deliver faster with fewer tokens, fewer rounds and less waiting — **never** by
losing quality (§9). A project may add rules in `$PROJECT/rules/`, never weaken §9.

## 1. Track

Every iteration runs as `lite` or `full` (`state.yaml > track`). The orchestrator recommends
one in the same line that confirms the version id, and the human picks.
- `lite` — no new or changed tables, no auth/roles/permissions, no payments, no public
  endpoint that takes personal data. Typically UI, copy, config, docs or a small API change.
  Grill: BLOCKERs asked, everything else shown at the gate. Tech design: SMALL only, never
  reviewed (anything BIG → ask the human to switch to `full`).
- `full` — everything else. The stages as the workflow lists them.

## 2. Right size by judgement — no hard caps

Nothing is capped: not document length, ACs, tasks, capabilities, questions, rounds or
retries. Numbers anywhere in the kit are *usual sizes* to help the human judge, never a stop.
Every detail and case the work needs is written; trimming to look small is forbidden.

**Keep whole is the default.** A medium iteration — one outcome, even with several
capabilities, a few apps and a few dozen ACs — stays whole. Every iteration pays a fixed cost
(intake, spec, grill, plan, verify, pull request), so splitting too fine wastes as much as an
iteration too big.

**Iteration split** — recommend one only when **both** hold:
1. the work holds clearly separate outcomes a user or developer can use on their own, and
2. each slice would be a worthwhile iteration in its own right — a real feature path, not a
   single field, toggle, counter, checklist, copy change or one screen state.

How to slice:
- Vertically: a thin path through every app it needs (screen + api + data), not one layer at
  a time. First slice = the core path the rest builds on (e.g. email + password before Google).
  Then by dependency, then risk or unknowns (early), then value.
- Each slice shippable and testable alone; never split one outcome so neither half works.
- No split when the parts cannot be used or tested apart, or when it costs more (repeated
  setup, docs, reviews) than it saves.
- **No tiny slices:** a small piece rides along with its slice (the referral-source field goes
  with registration, page-view counting with the pet page). Prefer 2–3 substantial slices.
- **Merge too-small work:** a row or input that is only a small piece of a neighbouring
  feature → recommend merging it into that row (or batching, §3).
- Always offer "keep it whole"; the human decides (`state.yaml > size_decision`). Split-off
  parts become `planned` roadmap rows (same feature → next PATCH ids, e.g.
  `0.1.0-sign-in-password`, `0.1.1-sign-in-google`), listed in Out of scope with their ids.
  Roadmap rows change only with the human's yes (constitution §10.3).

**Task split** — one task = one cohesive change with its own runnable `done_when`. Not too
small (each task costs a build and a review — never one task per file or tiny step); not too
big (a builder must hold it in one run, about ≤ 2 h); risky parts (auth, permissions,
migrations on data, payments) in their own task; order so each wave unblocks the next.

**Where it is judged:** intake (first, for every input), the iteration doc, the grill and the
plan. `$KIT/scripts/check-size.py` prints capabilities, apps, ACs and tasks next to the usual
sizes after each of those stages (no model tokens) for the gate summary. It never blocks.

**Detail files** (optional): long detail only some tasks need (full variable lists, error
tables, contracts, setup steps, UI copy) may live in `details/<topic>.md`, linked from its spec
or design section and reviewed with it; tasks cite them in `design_refs`, so each brief
carries only what that builder needs.

## 3. Batching roadmap rows

`/run next --project <name> --batch 2` runs the next two `planned` rows as **one iteration**:
one intake, one spec, one grill, one tech design, one plan, one build, one verify, one pull
request, one session. The fixed cost of an iteration is paid once for both rows.
- **When it fits:** the rows are related (same release, shared apps, data or screens — e.g.
  sign-in + create Pet ID). The orchestrator says in the confirm line why they fit, or
  recommends running them separately when they do not (unrelated, or one is risky and large).
  2 is the usual batch; more only on the human's yes.
- **One folder, every row visible:** the folder and branch take the first row's version id;
  `state.yaml > rows` lists every row id. On the roadmap each row stays its own line with
  status and stage; the later rows' Notes say `in batch <first id>`.
- **Docs per row inside one set:** `input.md` and `intake.md` have a section per row;
  `strategic-outcome.md` has one SO per row (`SO-001`, `SO-002`); every capability names its
  row; ACs are numbered across the batch; every task has a `row:` field; `verification.md`
  reports ACs per row. The pull request title and body name every row.
- **One row blocked:** the orchestrator asks: wait, or take that row out of the batch (back to
  `planned` with its notes) and finish the other.
- **Close:** every row in the batch → `done` on the roadmap.

## 4. Rounds — resolve at once, keep going only for what is open

- **One pass resolves everything it can:** every question a stage has, asked at once, most
  important first, related ones grouped, each with options and a recommendation — so "accept
  all recommended" is one reply. Ask only what the human alone can answer (§5 first); find the
  rest in the docs, the code and `decisions.md`.
- After the answers: **all resolved → done.** Still open → keep resolving only those (no
  checklist re-run, re-check only the changed parts). An answer that **contradicts** another
  answer, the spec or the code → one round on just that contradiction.
- Grilling and design review go on while a BLOCKER or MAJOR is open. MINORs are not asked;
  they come at the gate with recommendations, accepted or changed in one reply. If a round
  opens about as many findings as it closes (not converging), the orchestrator says so and
  asks: continue, accept the rest as known risks, or rewrite that part.
- Answers, changes and retries **continue the same agent** (context kept). A fresh agent only
  for a new stage, for independence (griller, qa), or when the earlier one is gone.
- Retry after a qa fail: go on while each retry clears findings, one step stronger each time.
  When a retry clears nothing new, or the same finding fails twice, stop and ask with options.

## 5. Decisions — learn from the human, decide only the very small

The kit learns how the human decides, so it asks less over time without deciding for them.
- **Decision log:** `projects/<name>/.agent/decisions.md` (from `$KIT/templates/decisions.md`).
  After every answer the human gives to a question or gate, the orchestrator appends one row:
  date, iteration, the question in a few words, what was recommended, what the human chose,
  `accepted` or `countered`, and — when countered — why, in the human's words.
- **Lessons:** at close, the orchestrator reads the iteration's rows and adds or updates short
  lessons (`L-n: for <kind of choice>, the human prefers <x> because <y>`). A countered
  recommendation always becomes or changes a lesson. Agents get the lessons that apply in their
  brief, and recommend in line with them.
- **Very small decisions** may be taken without asking — the recommended option, or what a
  lesson says — only when **all** hold: reversible inside this iteration; inside one task or
  area; no change to the spec, ACs, scope or behaviour a user sees; no naming or copy a user
  sees; no security, privacy, personal data, cost, new dependency or service; not hard to undo.
  Each is recorded in `decisions.md` as `auto` with its reason, and listed under "Decided for
  you" in the next gate summary, where the human can counter it (that becomes a lesson).
- **Everything else is asked**, as constitution §1 says, with options and a recommendation —
  and, when a lesson applies, "last time you chose <x>" next to it. Unsure whether it is very
  small → it is not; ask.

## 6. Briefs and code map

- Builder and qa read a brief made by `$KIT/scripts/make-brief.py` (the task or batch, its ACs,
  the spec hand-off and tech-design sections it needs, the human's decisions, changes after
  approval and accepted risks, the lessons from `decisions.md`, the code map, and the build
  sections of the constitution and of this file) — not the whole `tasks.yaml`, spec, tech
  design or constitution. When the brief is not enough, the agent opens the section it needs —
  quality first, tokens second.
- **Code Scout index, always:** a nested, small index kept by script (no model tokens) —
  `dev-os/.code-scout/root.json` (the kit and every project) → `projects/<p>/.agent/index/
  index.json` (apps) → `<app>.json` (features, shared areas, `patterns`: what to copy for a new
  endpoint, page, form…) → `<app>/<feature>.json` (files: role, symbols, routes). Nobody reads
  the JSON whole: `python3 -I .agent/scripts/code-scout.py show | find | for-files` returns one
  level or one slice. The orchestrator runs `code-scout.py build <p>` before build and at close
  (only changed files are re-read; the project index is committed in the project repo, so a
  fresh session has it); the `code-scout` agent (Haiku) fills missing `patterns` once per app.
  Every brief includes the index slice for its tasks' files and the app's patterns, so builders
  copy existing patterns and go straight to the files instead of exploring.

## 7. Build and QA

- **Batches:** only small `mechanical` tasks (config, docs, copy) of one wave and app share a
  build and one qa review. `standard` and `risky` tasks are built and reviewed alone.
- **QA reports must-fix only:** qa checks only the changed files and the task's or batch's
  checks (`done_when`, lint and typecheck of the touched app). MUST-FIX goes back to the
  builder. SHOULD-FIX items go to `deferred.md` in the iteration folder — never a question; the
  verify gate shows their count and path, and the human picks any to carry into a later row.
- **Full test suite once:** the whole suite runs at verify, once per iteration (or batch of
  rows), not after every task.
- **Tech-design review only when risky:** a BIG design is reviewed by the griller only when it
  touches auth, roles or permissions; a migration on existing data; payments; a public endpoint
  with personal data; or a new external service. Any other design (BIG or SMALL) goes straight
  to its gate, with the reason in the summary.

## 8. Short reports, minimal code

- Agent → orchestrator reports (the output contracts) are terse: fragments are fine, usually
  well under ~15 lines plus any questions, no restating the brief, no pleasantries. Anything the
  human reads — spec, intake, design, reviews, gate summaries, questions — stays in plain, full
  English (constitution §3.3). Status lines to the human are short.
- Code: write only what the task needs — no speculative helpers, options, abstractions, config
  or comments that repeat the code. Never at the cost of an AC case, an error path, input
  validation or a test the spec or project rules ask for.

## 9. What never gets cut

The detail and cases the work needs (§2); every `done_when` run by the builder and re-run by a
fresh qa; qa and griller independent of the author; every AC checked in verify; risky tasks
alone on Opus · high; every gate a human yes; every decision bigger than §5's "very small"
asked of the human.

## 10. Size is judged where an iteration is born

- **Input** (`/run feature`, `/run bugfix`, `/run next`, any `--input` file): intake first lists
  the separate outcomes asked for. Only when both split conditions of §2 hold does it make a
  split its first question (recommended slices, or keep whole); a medium, single-outcome
  iteration goes ahead whole without asking. Too small → it may recommend merging with a
  neighbouring row or batching (§3).
- **Roadmap rows:** one usable outcome each, titled by that outcome, with a size guess in Notes
  (`size: lite|full`). Setup is sliced the same way (e.g. monorepo + api, app shells, ui + theme).
