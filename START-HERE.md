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
Start Claude Code in `dev-os/` with **Opus** selected. Restart it after step 2 if it was already open.

## 5. First run
```
/run feature "<title>" --project <name>
```
Other commands: `/run bugfix "<title>" --project <name>`, `/run resume <id>`, `/run status`, `/run list`.

You approve the intake, spec, grilled spec, task plan and verification. Tasks are built and
reviewed without stopping unless one fails twice or hits a spec gap. Merging into `main`
always asks you.
