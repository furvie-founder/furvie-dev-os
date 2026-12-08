# <project name> — docs

Agents read this file first, then only the files their stage needs.

## Structure

```
docs/
├─ README.md                 map of docs/ — agents read it first
├─ product/
│  ├─ overview.md            vision, users, what it does and doesn't do
│  ├─ roadmap.md             one row per iteration: version id, feature, workflow, status, stage
│  └─ theme.md               the project's look (frontend): colours, fonts, sizes + preview
├─ architecture/
│  └─ overview.md · data-model.md · api.md · infrastructure.md
└─ iterations/
   └─ <CODE>-0.1.0-<feature-slug>/ (one folder per /run, named by version id)
      input.md               your input, exactly as given
      intake.md              the same, cleaned: proper format, plain language, Q&A
      iteration.md           anchor: what, why, version, before/after, downstream
      strategic-outcome.md   SO-001: what becomes true for users or the business
      capabilities.md        C-001…: what the system must do
      intent-specs.md        IS-001…: behaviour, acceptance criteria, hand-off to agents
      risks.md               R-001…: risk gates with yes/no criteria
      tech-design.md         only if architecture changes
      design/                only if pictures were given: the pictures + design.md
      grill-log.md · tasks.yaml · task-reviews/ · verification.md · state.yaml
```

Bugfix iterations have `input.md`, `intake.md` and a single `bugfix-spec.md` instead of the five
spec files.

Version ids: `<CODE>-<MAJOR>.<MINOR>.<PATCH>-<slug>` — MAJOR = release (0 before the first),
MINOR = feature number, PATCH = iteration of that feature (upgrades and bugfixes). Ids inside an
iteration (SO, C, IS, R, AC, T) restart at 001 each iteration.

## What each file holds

| Folder / file | What it holds | Who changes it |
| --- | --- | --- |
| `product/overview.md` | Vision, users, stakeholders, what the product does | The human (agents may propose edits in a spec) |
| `product/roadmap.md` | Every iteration: version id, feature, title, workflow, status, stage | Orchestrator keeps status current; the human plans |
| `product/theme.md` | The project's look: colour roles, fonts, scales, do's and don'ts, preview | `setup-project`; changes need the human's approval |
| `architecture/overview.md` | Apps, packages, how they talk to each other | Builder, through a planned task |
| `architecture/data-model.md` | Tables, fields, relations, personal data and why | Builder, through a planned task |
| `architecture/api.md` | Endpoints: method, path, auth, request, response, errors | Builder, through a planned task |
| `architecture/infrastructure.md` | Hosting, environments, secrets (names only), deploy | Builder, through a planned task |
| `iterations/<version-id>/` | One folder per iteration: input, intake, the five spec files (or a bugfix spec), tech design (if architecture changes), tasks, reviews, verification | The workflow (`/run`) |

`product/` is what and why. `architecture/` is how it is built **now** — it must match the code.
