# Start here — Development OS

## 1. Unzip
Unzip this file inside `dev-os/`. You get:
```
dev-os/
├─ .agent/          the agent kit (read .agent/README.md)
└─ START-HERE.md    this file
```
`.agent/` and `.claude/` start with a dot, so they are hidden — use `ls -la` or "show hidden files".

## 2. Install
```bash
cd dev-os
.agent/install.sh
```
This links the skills and agents into `.claude/`, and creates `.claude/settings.json`,
`CLAUDE.md` and `projects/`.

## 3. Add a project
```bash
.agent/install.sh --project <name>
```
Then:
- Fill in `projects/<name>/.agent/project.yaml` (description, apps, commands).
- Make `projects/<name>/` a git repo with a first commit on `main`
  (`git init -b main` or clone it; the script tells you what is missing).
- Optional: add project rules in `projects/<name>/.agent/rules/`.

## 4. Open Claude Code
Start Claude Code in `dev-os/`. Restart it after step 2 if it was already open.
Model: **Opus** for the main session on the standard profile. On Pro or another limited plan set
`model_profile: economy` in `project.yaml` and select **Sonnet** (Opus is then used only for risky
build tasks).

## 5. First run
Set the project up once, then work down the roadmap:
```
/run setup --project <name>
/run next --project <name>              # next roadmap row
/run next --project <name> --batch 2    # two related small rows as one iteration
```
Work that is not on the roadmap: `/run feature "<title>" --project <name>` or
`/run bugfix "<title>" --project <name>`. Also: `/run resume <id>`, `/run status`, `/run list`.

## 6. What you approve
You approve the intake (skipped for a roadmap row when nothing is unclear), the grilled spec,
the tech design (when the work touches architecture), the task plan (already checked by script)
and the verification. Tasks are built and reviewed without stopping unless a fix stops improving
or a spec gap comes up. Very small decisions Claude takes itself are logged in the project's
`.agent/decisions.md` and listed at the next approval so you can counter them. Merging into
`main` always asks you.

Start a fresh session (`/clear`) after each iteration closes: one iteration per session keeps
it fast and cheap. Details: `.agent/README.md` and `.agent/workflow.html`.
