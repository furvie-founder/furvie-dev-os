# Development OS

Every coding session starts here. Shared kit in `.agent/`, project repos in `projects/`.

- Always follow `.agent/rules/constitution.md` and `.agent/rules/lean-delivery.md`.
- Project setup: `/run setup --project <name> [--add-app]`.
- Next roadmap item: `/run next --project <name>` (two related rows as one iteration: add `--batch 2`).
- Development work: `/run feature "<title>" --project <name>`, `/run bugfix "<title>" --project <name>`,
  `/run resume <version-id>`, `/run status`, `/run list`.
- Never decide for the human: options, a recommendation, then ask. Only very small, reversible
  choices (lean-delivery §5) are taken without asking — recorded in the project's
  `.agent/decisions.md` and listed at the next gate so the human can counter them.

## Map
| What | Where |
| --- | --- |
| Projects (each its own git repo) | `projects/<name>/` |
| Project settings | `projects/<name>/.agent/project.yaml` |
| Project rules | `projects/<name>/.agent/rules/` |
| How the human decides (log + lessons) | `projects/<name>/.agent/decisions.md` |
| Git + check helper | `python3 -I .agent/scripts/devos.py status` (also where, start, commit-task, commit-docs, check, brief, pr) |
| Code index (Code Scout) | `python3 -I .agent/scripts/code-scout.py show` → project → app → feature |
| Project docs | `projects/<name>/docs/` (start at `docs/README.md`) |
| Iterations | `projects/<name>/docs/iterations/` |
| Roadmap + status | `projects/<name>/docs/product/roadmap.md` |
