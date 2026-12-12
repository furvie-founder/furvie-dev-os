# Development agent kit — v0.7

One development process for every coding project: **agents (roles) use skills, an orchestrator
runs workflows, the human approves every gate.**

Interactive guide: open `.agent/workflow.html` in a browser.

## Naming rules

- **Workflows** are kinds of work: `feature`, `bugfix`.
- **Stages** are steps inside a workflow: `intake`, `spec`, `grill-spec`, `tech-design`, `plan`, `build`, `verify`.
- **Agents** are roles, named as nouns: who does the work.
- **Skills** are actions, named verb-first: what gets done.
- **Files** are named after what they contain.

## Workflows

```
setup:    /run setup --project <name> [--add-app] → questions (product, apps, stack, theme)
          → project.yaml, README, overviews, theme.md + preview ✋ (once per project / new app)

feature:  intake ✋ (input → intake → iteration doc + strategic outcome)
          → spec (capabilities, intent specs, risk gates) → grill-spec ✋ (locks spec)
          → tech-design* → [review-tech-design**] → approval ✋ (locks tech design)
          → plan + plan check ✋ → build (batch loop) → verify ✋ (ACs + risk gates)

bugfix:   intake ✋ (input → intake) → bugfix spec → grill-spec ✋ (locks spec)
          → tech-design* → [review-tech-design**] → approval ✋ (locks tech design)
          → plan + plan check ✋ (first task: failing repro test) → build (batch loop) → verify ✋
```

✋ = stops for your approval. The spec has no gate of its own: grill-spec reviews it and you
approve both together.
\* Only when the iteration touches architecture: database (tables, fields, migrations), backend
structure (new module, controller, service), API (endpoints, contracts), integrations,
background jobs, or auth/roles/permissions. Not UI. The orchestrator asks you at the grill-spec
gate; "no" skips the stage.
\*\* The AI review runs only for BIG **and risky** changes (constitution §13.3). Your approval always happens.

| Size | Examples | What happens |
| --- | --- | --- |
| BIG | a new table; a new module, controller or service; a new endpoint or a changed endpoint contract; a new integration or background job; any change to auth, roles or permissions; a destructive migration (drop or rename with data) | AI review (`review-tech-design`) when also risky (auth, money, personal data, a migration on rows with data, a new public endpoint), then your approval |
| SMALL | a new optional field, a new index, an extra field in a response | your approval only |

If unsure, it's BIG. If the planner or builder later finds an architecture change that is not in
a locked tech design, it stops and raises a spec gap. Full rules: constitution §13.

## Input and intake

- **Input** is what you give, in your own words, any language: text after `/run`, a file
  (`--input path`, optionally from `templates/input.md`), or your answers. Saved as `input.md`,
  never edited.
- **Intake** (`write-intake`) turns it into `intake.md`: the standard headings, plain English a
  non-technical reader understands, meaning kept (nothing added, dropped, strengthened or
  weakened), plus question rounds for anything missing, vague, contradictory or that only you can
  decide. `--research` adds a short web research summary. `--design <folder>` adds pictures
  (screens, popups, parts; exact, layout or idea only) — see Design pictures below.

## Versions and ids

```
FID-0.1.0-owner-login
│   │ │ │
│   │ │ └─ PATCH  iteration of that feature: 0 first, then 1, 2… for upgrades and bugfixes
│   │ └─── MINOR  feature number — each new feature takes the next one
│   └───── MAJOR  release: 0 before the first public release, then 1, 2… (only you raise it)
└───────── product code (project.yaml > code)
```

Folder, branch (`feature/FID-0.1.0-owner-login`) and roadmap row all use the version id. Ids
inside an iteration — `SO-001`, `C-001`, `IS-001`, `R-001`, `AC-01`, `T-01` — restart in every
iteration; from another iteration write `FID-0.1.0-owner-login/IS-002`. Traceability: task → AC →
IS → C → SO, and R → SO + C (constitution §14).

## Name map

| Stage | Agent | Skill | File | Model · effort |
| --- | --- | --- | --- | --- |
| intake | spec-writer | write-intake | intake.md (from input.md) | Sonnet · medium |
| intake (feature) | spec-writer | write-iteration | iteration.md, strategic-outcome.md | Opus · high |
| spec | spec-writer | write-feature-spec / write-bugfix-spec | capabilities.md, intent-specs.md, risks.md / bugfix-spec.md | Opus · high |
| grill-spec | spec-griller | grill-spec | grill-log.md → "Spec review" | Opus · high |
| tech-design | spec-writer | write-tech-design | tech-design.md | full: Opus · high · lite: Sonnet · medium |
| review-tech-design (BIG only) | spec-griller | review-tech-design | grill-log.md → "Tech design review" | Opus · high |
| plan | task-planner | plan-tasks | tasks.yaml | Sonnet · high |
| build (per batch) | builder | build-task | code + one commit per task | by task: mechanical Haiku · low · standard Sonnet · medium · risky Opus · high |
| review (per batch) | qa | review-task | task-reviews/B-01.md | same as the builder's last run, never below Sonnet |
| verify | qa | verify-work | verification.md | Sonnet · medium |
| (runs everything) | orchestrator = main session | run (`/run …`) | state.yaml, roadmap.md status | Opus (`standard`) · Sonnet (`economy`) — pick it with `/model` |
| (helper, read-only on code) | code-scout | — | Code Scout index (`scripts/code-scout.py`): project → app → feature → files, plus each app's patterns | Haiku · low |

A qa fail goes back to the same builder with qa's full findings, one step stronger each time
(effort, then model), while each retry clears findings. When it stops improving, it asks you. Full table: constitution §12.4.

## Saving usage (Pro and other limited plans)

Set `model_profile: economy` in the project's `project.yaml`: the main session and the
planning stages run on Sonnet; Opus is kept only for risky build tasks, their review and
retries (constitution §12.4). Habits that save as much:
1. One iteration per conversation — `/clear` after an iteration closes (old chat is re-sent
   with every message).
2. `/compact` when a long iteration's chat gets big.
3. Start the session on the profile's model: `/model sonnet` for economy.
4. Answer a gate in one message: "approved", or every change at once.
5. Pick `lite` for small work (no tables, auth, payments or personal-data endpoints) when the
   iteration starts.

What the kit does for you — all in `rules/lean-delivery.md`, always on with the constitution:
- **Batch roadmap rows:** `/run next --project <name> --batch 2` runs two related rows as one
  iteration — one intake, spec, grill, plan, build, verify, pull request and session. Each row
  keeps its own line on the roadmap (`in batch <id>`), its own SO and its tasks.
- **Track** `lite` | `full`, chosen at start: lite has a lighter grill and no tech-design review.
- **No hard caps; split well:** no limit on length, ACs, tasks, questions, rounds or retries.
  Keep whole is the default; split only into substantial, separately usable slices; tiny
  pieces ride along with their feature.
- **Rounds:** every question of a stage at once, with recommendations. All resolved → done;
  still open → only those; a contradiction → one round on just that. MINORs accepted in one
  reply at the gate. Answers and retries continue the same agent.
- **It learns how you decide:** every answer you give is logged in the project's
  `.agent/decisions.md` (recommended, chosen, accepted or countered and why); at close it
  writes lessons, and agents recommend in line with them. Only very small, reversible choices
  are taken without asking — recorded and listed at the next gate under "Decided for you".
- **Code Scout index:** a nested index — dev-os → project → app → feature → files (role,
  symbols, routes) plus "copy this for a new endpoint / page / form" patterns — kept by
  `scripts/code-scout.py` with no model tokens, updated only for changed files. Agents ask it
  for one level or slice (`show`, `find`, `for-files`), never read it whole.
- **Briefs:** builder and qa read a few-KB brief (task, ACs, spec hand-off, cited design
  sections, your decisions and lessons, the index slice for the task's files), not whole files.
  Builders copy existing patterns instead of exploring.
- **Plans are checked by script:** `scripts/check-plan.py` checks every plan before you see
  it — every AC proved by a task, every design section cited, no missing or circular
  dependency, waves and batches sound. Problems go back to the planner first.
- **Lean QA:** only changed files and the task's checks; must-fix only — SHOULD-FIX goes to
  `deferred.md`, shown at verify. Full test suite once, at verify. Mechanical tasks are batched;
  standard and risky tasks are built and reviewed alone.
- **Tech-design review only when risky** (auth, permissions, migrations on existing data,
  payments, public personal-data endpoints, new external services).
- **Short reports, minimal code** — never at the cost of an AC case, error path or test.

## Run the roadmap

`/run next --project <name>` starts the next `planned` roadmap row. It writes `input.md` from the
row, its feature-sheet rows (`docs/product/feature-sheet.md`; convert an .xlsx with
`scripts/xlsx-to-md.py`) and `overview.md`, and adds the row's Stitch screens as design pictures
(Use: exact). Intake asks only about real gaps; with none, the intake gate passes by itself and
you first see the spec (constitution §4.4). Every other gate is unchanged. One iteration at a
time unless you choose to stack.

`/run next --project <name> --batch 2` takes the next two related, small rows as one iteration:
one spec, one plan, one build. Each row keeps its own strategic outcome, its own tasks (`row:`)
and its own roadmap status (rules/lean-delivery.md §3).

## Design pictures

Optional. `--design <folder>` → copied to `iterations/<id>/design/`. Intake opens each picture
once, asks what it is (screen, modal, component, section, flow) and how to use it, and writes
`design.md` with a text description. After that:

| Use | Builder | Reviewer |
| --- | --- | --- |
| exact (very close) | opens it | opens it and compares with a screenshot |
| layout | opens it | text only |
| reference (idea) | opens it | text only |

Spec, plan and retries use the text only; each builder opens only its own task's pictures.
Design-tool HTML (e.g. a Stitch export) works too: the run renders each chosen screen to PNG
and keeps the HTML, which the builder reads for exact words and spacing (never pasted in).
No pictures → the design skill designs the screens inside the theme.

## Where it goes

Every session starts in **`dev-os/`** — the Development OS.

```
dev-os/                           ← start Claude Code here, always
├─ .agent/                        this kit ($KIT)
│  ├─ agents/                     roles (orchestrator.md is loaded by /run, not installed)
│  ├─ skills/                     one folder per skill
│  ├─ workflows/                  feature.yaml, bugfix.yaml
│  ├─ rules/                      constitution.md, lean-delivery.md, coding/
│  ├─ scripts/                    see "Scripts" below
│  ├─ templates/                  see below
│  ├─ workflow.html               interactive guide
│  └─ install.sh
├─ .claude/                       made by install.sh: skills/ + agents/ links, settings.json
├─ .code-scout/root.json          Code Scout root index (gitignored, rebuilt by script)
├─ CLAUDE.md                      made by install.sh from templates/CLAUDE.devos.md
└─ projects/
   └─ <name>/                     own git repo (install.sh --project <name>)
      ├─ .agent/                  $PROJECT: project.yaml (incl. code), rules/, workflows/ (optional overrides),
      │                           decisions.md (your answers + lessons), index/ (Code Scout)
      ├─ CLAUDE.md                from templates/CLAUDE.project.md
      └─ docs/
         ├─ README.md             map of docs/ — agents read it first
         ├─ product/              overview.md, roadmap.md (every iteration + status)
         ├─ architecture/         overview.md · data-model.md · api.md · infrastructure.md
         └─ iterations/
            └─ FID-0.1.0-owner-login/
               input.md · intake.md · iteration.md · strategic-outcome.md · capabilities.md ·
               intent-specs.md · risks.md · tech-design.md (if needed) · grill-log.md ·
               tasks.yaml · briefs/ · task-reviews/ · deferred.md · verification.md · state.yaml
```

## Templates

| Template | Becomes | Filled by |
| --- | --- | --- |
| input.md | optional form you fill; passed with `--input` (has a Design field: folder of pictures) | you |
| design.md | iterations/<version-id>/design/design.md (only with pictures) | spec-writer (`write-intake`) |
| README.project.md | projects/<name>/README.md | setup-project |
| theme.md | projects/<name>/docs/product/theme.md (+ design-preview.html) | setup-project, approved by you |
| state.yaml | iterations/<version-id>/state.yaml | orchestrator (`run`) |
| intake.md | iterations/<version-id>/intake.md | spec-writer (`write-intake`) |
| iteration.md | iterations/<version-id>/iteration.md | spec-writer (`write-iteration`) |
| strategic-outcome.md | iterations/<version-id>/strategic-outcome.md | spec-writer (`write-iteration`) |
| capabilities.md | iterations/<version-id>/capabilities.md | spec-writer (`write-feature-spec`) |
| intent-specs.md | iterations/<version-id>/intent-specs.md | spec-writer (`write-feature-spec`) |
| risks.md | iterations/<version-id>/risks.md | spec-writer (`write-feature-spec`) |
| bugfix-spec.md | iterations/<version-id>/bugfix-spec.md | spec-writer (`write-bugfix-spec`) |
| grill-log.md | iterations/<version-id>/grill-log.md | spec-griller (`grill-spec`, `review-tech-design`) |
| tech-design.md | iterations/<version-id>/tech-design.md | spec-writer (`write-tech-design`) |
| tasks.yaml | iterations/<version-id>/tasks.yaml | task-planner (`plan-tasks`) |
| task-review.md | iterations/<version-id>/task-reviews/B-01.md (or T-01.md) | qa (`review-task`) |
| deferred.md | iterations/<version-id>/deferred.md (SHOULD-FIX items for later) | qa (`review-task`) |
| decisions.md | projects/<name>/.agent/decisions.md (every answer, accepted or countered, + lessons) | orchestrator |
| verification.md | iterations/<version-id>/verification.md | qa (`verify-work`) |
| claude-settings.json | dev-os/.claude/settings.json | install.sh (once) |
| CLAUDE.devos.md | dev-os/CLAUDE.md | install.sh (once) |
| project.yaml | projects/<name>/.agent/project.yaml | install.sh --project, then you |
| CLAUDE.project.md | projects/<name>/CLAUDE.md | install.sh --project |
| docs/ (7 files; theme.md added by setup) | projects/<name>/docs/ — README, product/, architecture/ | install.sh --project, then you and the builder |

## Scripts

Plain Python, no model tokens. Run from `dev-os/` with `python3 -I .agent/scripts/<name>`.

| Script | What it does |
| --- | --- |
| `preflight.py <project-root>` | Before an iteration starts: Node, package manager, Docker, gh, free ports (changes nothing) |
| `check-size.py` | Advisory size report after intake, spec, tech design and plan (never blocks) |
| `check-plan.py` | Before the plan gate: every AC proved, design sections cited, deps, waves, batches |
| `make-brief.py <iteration> <T-xx\|B-xx>` | Writes `briefs/<id>.md`: only what the task or batch needs |
| `code-scout.py` | Code Scout index: `build`, `show`, `find`, `for-files`, `status`, `set-pattern` |
| `xlsx-to-md.py` | Converts a feature sheet .xlsx to markdown |
| `devos.py <command> <version-id>` | Command helper for the repeated steps: `where`, `status`, `start` (work branch), `commit-task`, `commit-docs`, `check`, `brief`, `pr`. Finds the project from the id. Never merges, pushes `main`, force-pushes, deletes branches or stages env files |

## How a run works

0. Once per project (and per new app): `/run setup --project <name>` — answers the questions,
   writes the project docs and theme, ✋ approval.
1. Open a fresh Claude Code session in `dev-os/` → `/run next --project <name>` (roadmap), or
   `/run feature "Owner login" --project <name>` plus your text (or `--input file.md`).
   Upgrade: `--upgrades FID-0.1.0-owner-login`. Bug: `/run bugfix …`. A pre-flight check runs first.
2. The main session becomes the **orchestrator**: proposes the version id and confirms it with
   you, creates the iteration folder, `input.md`, `state.yaml`, the branch and the roadmap row.
3. Each stage goes to its agent (a fresh subagent with a small brief, on the stage's model and
   effort). Agents can't talk to you directly — they hand their questions to the orchestrator,
   all in one round. Very small decisions are taken, logged in `decisions.md` and shown at the
   next gate; every answer you give is logged with lessons that later runs read.
4. Every stage writes its files and stops at a gate. Only your explicit approval moves it on.
   After the spec is locked you're asked whether it touches architecture; if yes, a tech design
   is written (and reviewed when BIG and risky) and locked before planning. The plan is checked
   by `check-plan.py` before you see it.
5. Build: Code Scout index is built (script) → next ready batch → `make-brief.py` → builder (`build-task`) → qa (`review-task`) → done, or back
   to the same builder with qa's findings (one step stronger each time; asks you when it stops improving).
   qa blocks only on must-fix; the rest goes to `deferred.md`. The index is rebuilt after each batch.
6. qa (`verify-work`) checks every acceptance criterion and every risk gate → `verification.md`
   → you close it; a pull request is opened.
7. If the iteration changed apps, data, API or infrastructure, a planned task updates
   `docs/architecture/`; verify checks it.
8. `/run resume <version-id>` continues anytime; `/run status` lists open iterations.
9. When the iteration closes, start a fresh session for the next one (one iteration per session).

## Git

- `dev-os/` has its own repo for the kit only; all workflow git (branches, task commits, pull
  requests) runs inside each project's repo (`projects/<name>`).
- One branch per iteration: `<workflow>/<version-id>`, e.g. `feature/FID-0.1.0-owner-login`,
  `bugfix/FID-0.3.1-qr-showcase`. Created at `/run` start from an up-to-date `main`.
- One commit per task (`T-01: <title>`), plus one per retry, pushed to that branch automatically.
- Iteration documents are committed to the same branch after each gate and each reviewed task.
- At close: pull request opened; **merging into main always asks you**.
- If an iteration needs another unmerged iteration's code, you choose per case: wait for the
  merge, or stack the branch on it.

## Install

```bash
cd dev-os
.agent/install.sh                    # .claude/ links + settings.json, CLAUDE.md, projects/
# restart Claude Code in dev-os/ (Opus) so it loads the skills and agents

.agent/install.sh --project <name>   # projects/<name>/: .agent/project.yaml, rules/, CLAUDE.md, docs/
# then: set code + fill in project.yaml, and make sure the project is a git repo with a first commit on main
```

Re-running is safe: links are refreshed and existing files are never overwritten. If you move
or rename `dev-os/`, run `.agent/install.sh` again (the links use full paths).

`settings.json` asks before merging, pushing to `main`, force-pushing and deleting branches,
and blocks reading `.env` files. Opening pull requests needs the GitHub CLI (`gh auth login`).

## Limits

- Workflow YAML is followed by the orchestrator's instructions, not enforced by a program.
- Coding rules (`rules/coding/`) and per-tool coding skills (`nestjs-*`, `typeorm-*`, …) are in
  the kit — see `CODING-KIT.md`; each project picks its tools in `project.yaml > stack`. Backend
  plus Next.js / Tailwind / shadcn frontend. Each task in `tasks.yaml` names its coding skill; the builder
  and qa load it with its guidelines.
- Design pictures (Figma / Stitch exports) are inputs to the intake, not a separate design stage
  (see "Design pictures").
- Deploying is not part of the kit: workflows end at a merged pull request.
- Only two workflows: `feature` and `bugfix`. There is no hotfix path — every change needs an
  approved spec and plan.
