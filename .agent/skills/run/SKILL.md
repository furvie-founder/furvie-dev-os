---
name: run
description: Set up a project, or start or resume a development workflow in it. Use when the human says "/run setup --project <name>", "/run next --project <name>", "/run feature <title>", "/run bugfix <title>", "/run resume <version-id>", or asks to start, continue or check a piece of development work. Makes this session the Orchestrator.
---

# /run — start or resume a workflow

You are now the **Orchestrator**. First resolve `$PROJECT` and `$KIT` (step 1 below), then load
`$KIT/agents/orchestrator.md`, `$KIT/rules/constitution.md` and `$KIT/rules/lean-delivery.md`,
and follow them for the rest of the run.

## Usage

| Command | Does |
| --- | --- |
| `/run setup --project <name> [--add-app]` | Set up a new project, fill gaps in an existing one, or add an app (see below) |
| `/run next --project <name>` | Start the next `planned` roadmap row, with `input.md` built from the project's docs (see below) |
| `/run next --project <name> --batch 2` | Run the next two `planned` rows as one iteration: one intake, spec, grill, build, verify and pull request (lean-delivery §3) |
| `/run feature "<title>" --project <name>` + your text | New feature (next feature number); your text becomes `input.md` |
| `/run feature "<title>" --project <name> --input <file>` | Same, input from a filled input template or any file |
| `/run feature "<title>" --project <name> --upgrades <version-id>` | Upgrade of an existing feature (next PATCH of it) |
| `/run bugfix "<title>" --project <name>` | Bugfix of a feature (asks which; next PATCH of it) |
| add `--design <folder>` to feature or bugfix | Pictures of the screens, popups or parts (Figma / Stitch exports, reference images) |
| add `--research` to any of the above | Web research during intake |
| `/run resume <version-id>` | Continue an iteration from its `state.yaml` |
| `/run status [--project <name>]` | List open iterations and their stage |
| `/run list` | List available workflows (shared + project overrides) |

## Set up a project

`/run setup --project <name> [--add-app]` — run in the main session, no subagent, no iteration
folder, no branch:
1. Claude Code must be running in `dev-os/`. `projects/<name>/` missing → `./.agent/install.sh
   --project <name>` first (ask before running it).
2. Follow `$KIT/skills/setup-project/SKILL.md` (it picks new / fill / add-app mode and asks the
   questions).
3. ✋ Show what it wrote (and the theme preview); wait for approval. Only after approval commit the
   docs on `main` of the project repo (`git -C projects/<name> …`). Never push without asking.

## Next from the roadmap

`/run next --project <name>` — the human does not write the input; it is built from what the
project already records.
1. Claude Code runs in `dev-os/`; resolve the project (step 1 below).
2. **One at a time:** any roadmap row `in progress` or `waiting on human` → show it and ask:
   resume it (`/run resume`), or start the next one anyway (stacked on it). Never start two
   silently.
3. **Pick** the first row with status `planned`, in table order. None → say the roadmap is done.
3b. **Size** (lean-delivery §2, lean-delivery §10) — read the row (and the sheet rows and Stitch screens its
   Notes name). If it plainly holds separate usable outcomes, each worth an iteration on its own
   (lean-delivery §2 — keep whole is the default, no tiny slices), propose the split before
   starting (recommended first slice, the rest as rows, or keep whole) and ask; on a split,
   rewrite the row into those rows in `roadmap.md` (commit on the project repo's `main`, after
   the human's yes) and start the first one. Not plain → start; intake judges it (step 1b).
3c. **Batch** (`--batch <n>`, lean-delivery §3) — take the first `n` `planned` rows in order
   (size-check each as in 3b). Judge whether they fit one iteration: related (same release,
   shared apps, data or screens) and none large and risky on its own. Confirm in one line with
   your recommendation: "Next: <id 1> + <id 2> as one iteration (<why they fit>). Lite or
   full? (recommended: <x>)" — or recommend running them one at a time and say why. On yes:
   the iteration takes the first row's version id and title "<title 1> + <title 2>";
   `state.yaml > rows` lists every row id; `size_decision: "batch of <n> rows (human)"`; every
   row → `in progress` on the roadmap, later rows' Notes get `in batch <first id>`.
4. **Start** it as a new iteration with the row's version id and title (steps 2–8 below), with
   `state.yaml > source: roadmap`. Instead of asking for input, write `input.md` from (for a
   batch: one `## Row <id> — <title>` section per row, each built the same way):
   - the roadmap row (title, scope, release, Notes);
   - each `sheet: <rows>` in Notes → those rows of `docs/product/feature-sheet.md`, copied as is
     (an .xlsx only → convert first with `python3 -I $KIT/scripts/xlsx-to-md.py`), plus the
     sheet's "Decisions that override" list;
   - the parts of `docs/product/overview.md` the feature touches (journey steps, "never" rules);
   - `decide in grill: <x>` → listed under "Decide in grill" (intake does not ask these);
   - a header line: `Source: roadmap row <version id> (auto-built <date>)`.
   Each part is quoted with its source file; nothing is invented or reworded.
5. **Design:** each `Stitch: <screens>` in Notes → step 5b with those screens from
   `docs/product/design-source/` (`(_mobile)` = both versions), default **Use: exact** unless
   the row says otherwise.
6. Intake runs in **roadmap mode** (`write-intake`); its gate may auto-pass (constitution §4.4).

## Start a new iteration

0. Claude Code must be running in `dev-os/` (the folder that contains `.agent/` and
   `projects/`). If not, say so and ask the human to restart Claude Code there.
1. Resolve the project: `--project <name>` → `projects/<name>/`. No `--project` → list the
   folders in `projects/` that have `.agent/project.yaml` and ask which one. Never guess.
   That folder is the project root; its `.agent/` is `$PROJECT`; `$KIT` is `.agent/`.
   No `project.yaml` → stop and ask the human to run `.agent/install.sh --project <name>`.
   No `code` in `project.yaml` → ask for the product code and write it there.
2. Resolve the workflow: `$PROJECT/workflows/<name>.yaml` if it exists, else the shared
   `$KIT/workflows/<name>.yaml`. Not found → show `/run list` and ask.
3. Version id (constitution §14) — `<CODE>-<MAJOR>.<MINOR>.<PATCH>-<slug>`, from the folders in
   `docs/iterations/` and `docs/product/roadmap.md`:
   - **new feature** → current MAJOR, next free MINOR, PATCH `0`;
   - **upgrade** (`--upgrades`) → same MAJOR.MINOR, next PATCH of that feature; slug = the feature's;
   - **bugfix** → ask which feature it fixes (list them), then its next PATCH;
   - first iteration of a project with no code yet → `<CODE>-0.0.0-<slug>` (setup).
   **Size** first (lean-delivery §2, lean-delivery §10): keep whole is the default. Only if the input
   plainly holds separate usable outcomes, each worth an iteration on its own, propose a split into roadmap rows (next PATCH ids of this feature) or keep whole,
   and ask. Not plain → start; intake judges it (step 1b of `write-intake`).
   A roadmap row already planned for this feature keeps its number. Confirm the id, title and
   **track** with the human in one line before creating anything: "<id> — <title>. Lite or
   full? (recommended: <x> — <reason>)" (lean-delivery §1: `lite` = no tables, auth, payments
   or public personal-data endpoints).
3a. **Pre-flight** — once the human has confirmed, run
   `python3 -I $KIT/scripts/preflight.py projects/<name>`: Node against `.nvmrc`, the package
   manager, Docker (only if the project has a compose file), `gh` installed and logged in (only
   for a GitHub remote; needed to open the pull request at close) and the ports the apps and
   compose files use. It reads no `.env` file and changes nothing. `FAIL` → stop and tell the
   human how to fix it. `WARN` → show the lines with their fix; ask only if the warning blocks
   the work (for example a port the dev servers need), otherwise go on. Never stop a container or
   process yourself without asking.
4. Create `docs/iterations/<version-id>/` and copy `$KIT/templates/state.yaml` into it: id,
   version, feature, title, workflow, project, `research`, `track`, `rows` (this row, or every
   row of a batch), first stage, `status: in_progress`,
   today's date, and each stage's `model`/`effort` from the workflow — with
   `project.yaml > model_profile` applied (`economy` → constitution §12.4 economy rows); `lite` track → tech design Sonnet · medium (constitution §12.4).
5. **Input** → `docs/iterations/<version-id>/input.md`, exactly as given, never edited:
   - text in the `/run` message (everything after the command) → saved as is;
   - `--input <file>` → its content copied in as is;
   - files or links the human points to → their relevant content added with the source;
   - nothing → ask once: "Tell me what you want, in your own words — or answer my questions."
     The answers go into `input.md`.
   Answers the human gives later, during intake, are appended under `## Answers (<date>)`.
5b. **Design pictures** (only when `--design <folder>` or the Design field names a folder or
   files): copy the images (png, jpg, webp) into `docs/iterations/<version-id>/design/`, names
   lower-case with dashes, originals untouched, and copy `$KIT/templates/design.md` there.
   **Design-tool HTML** (e.g. a Stitch export: one folder per screen with `code.html`): copy
   only the screens the human names, as `<screen>.html`, and render each to `<screen>.png` at
   390 px and 1280 px (`<screen>-390.png`, `<screen>-1280.png`; Playwright, or Chrome headless
   `--screenshot`) so it can be looked at. Never copy reference images of other brands.
   Pictures pasted into the chat cannot be saved — ask for a folder instead. No pictures → no
   `design/` folder.
   After intake fills `design.md`: for each row with a **Crop** box, save
   `<name>.crop.png` (Python Pillow: crop by the percent box). Never re-open pictures yourself.
6. Git, inside the project root (`git -C projects/<name> …`): if the repo has no commits or no
   `main` branch yet, stop and ask the human to approve an initial commit on `main` (and a push,
   if a remote exists). Then record the branch `<workflow>/<version-id>` in `state.yaml > git`
   and run `python3 -I $KIT/scripts/devos.py start <version-id>`: it checks the tree is clean,
   branches from an up-to-date base, commits the iteration folder and pushes. A `REFUSED` line
   → ask the human about exactly that.
7. In `docs/product/roadmap.md`, add the row (or update its planned row): version id, feature,
   title, workflow, status `in progress`, stage.
8. Enter the Orchestrator loop.

## Resume

A fresh session is the normal way to start every iteration after the first (constitution §8.1):
all state is in `state.yaml` and the iteration files, so `/run next` and `/run resume` need no
earlier chat.

1. Find `projects/*/docs/iterations/<version-id>/state.yaml` (the product code makes it unique; if two
   match, ask which). Read it. Print the status line and the last gate result.
   No `track` (older iteration) → treat it as `full`; no `rows` → the iteration's own id; no
   `batch` in `tasks.yaml` → one task per batch. Never re-plan or re-write a running iteration's files to fit the new rules without
   the human's yes.
2. If `open_gaps` or `pending_questions` are not empty, deal with those first.
3. Continue the Orchestrator loop from `stage`.

## Status

Read every `projects/*/docs/iterations/*/state.yaml` with `status` not `done`/`cancelled`. Print a
table: project · id · title · workflow · stage · waiting on (human / agent) · last update.

## Stopping

The human can say "pause" at any time: finish writing `state.yaml`, print the resume command,
stop. Nothing is lost.
