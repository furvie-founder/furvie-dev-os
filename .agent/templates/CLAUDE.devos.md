# Development OS

Every coding session starts here. Shared kit in `.agent/`, project repos in `projects/`.

- Always follow `.agent/rules/constitution.md`.
- Project setup: `/run setup --project <name> [--add-app]`.
- Next roadmap item: `/run next --project <name>`.
- Development work: `/run feature "<title>" --project <name>`, `/run bugfix "<title>" --project <name>`,
  `/run resume <version-id>`, `/run status`, `/run list`.
- Never decide for the human: options, a recommendation, then ask.

## Map
| What | Where |
| --- | --- |
| Projects (each its own git repo) | `projects/<name>/` |
| Project settings | `projects/<name>/.agent/project.yaml` |
| Project rules | `projects/<name>/.agent/rules/` |
| Project docs | `projects/<name>/docs/` (start at `docs/README.md`) |
| Iterations | `projects/<name>/docs/iterations/` |
| Roadmap + status | `projects/<name>/docs/product/roadmap.md` |
