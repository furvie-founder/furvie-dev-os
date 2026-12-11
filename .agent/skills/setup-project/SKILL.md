---
name: setup-project
description: "Set up a project, or add an app to one, by asking the human in rounds — what it is, project type, apps, stack, theme, product code, repo — and write project.yaml, README, product and architecture overviews, theme.md with a preview, and the roadmap row that builds it. Writes no app code. Use for /run setup --project <name> (new project or filling gaps) and /run setup --project <name> --add-app."
---

# Set up a project (or add an app)

Run by the orchestrator in the main session (it asks the human directly; Opus · high).
Decides and documents only — the code is built afterwards by a normal iteration with the coding
skills. Ends at a ✋ gate: nothing is built until the human approves.

## Modes
- **new** — `projects/<name>/` missing or empty → run `.agent/install.sh --project <name>` first.
- **fill** — project exists but files are incomplete (e.g. no theme.md) → ask only what is
  missing; never overwrite an answer already in `project.yaml` without asking.
- **add-app** — `--add-app` → ask only about the new app (and its theme if it is a frontend).

## Questions (rounds of max 5, multiple choice where possible; always offer "other")
1. **Product** — what it is, who uses it, the main jobs, anything it must never do. (new/fill)
2. **Type** — backend only · frontend only · fullstack · (add-app: which kind of app).
3. **Apps** — for each: name, kind (`nestjs` · `nextjs` · `package`), purpose, path, domain.
4. **Stack** — offer the tools the kit has coding skills for (`$KIT/CODING-KIT.md`): validation,
   orm, db, auth, storage, styling, ui, test_unit, test_e2e. A tool with no skill is allowed but
   flagged: "no coding skill — the builder follows the guidelines only". Undecided → `<open>`.
5. **Theme** (any frontend) — where it comes from:
   brand MCP (brand name) · Figma (link) · brand guide or images (files) ·
   propose (the `$KIT/skills/frontend-design/SKILL.md` method: palette of 4–6 colours, fonts,
   type scale, radius, shadows, motion; checked against its generic defaults and for contrast).
   A new frontend app in an existing project uses the project theme unless the human asks for a
   variant.
6. **Identity** — product code (e.g. FID), GitHub repo, main branch exists? (new)

## Writes
| File | Content |
| --- | --- |
| `.agent/project.yaml` | code, type, apps (kind, path, domain), stack, conventions, theme {source, ref}; commands stay empty until built |
| `README.md` (root, from `$KIT/templates/README.project.md`) | what it is, apps table, stack, how to run locally (filled in by setup skills later) |
| `docs/product/overview.md` | product, users, main jobs, never-do list |
| `docs/architecture/overview.md` | apps, stack, how they connect (diagram), domains |
| `docs/product/theme.md` (from `$KIT/templates/theme.md`, frontend only) | source and ref, colour roles with hex + contrast, fonts, type scale, radius, shadows, motion, do's and don'ts; `design-preview.html` + screenshots at 390/1280 px |
| `docs/product/roadmap.md` | the rows for the iterations that build it, sliced by the split guide (constitution §8.4) — e.g. `0.0.0` monorepo + api + local database, `0.0.1` app shells, `0.0.2` ui package + theme; "Add <app>" likewise. Every row gets `size: lite\|full` in Notes. Feature rows you add follow the same rule. |

## Steps
1. Detect the mode; read what already exists.
2. Ask the rounds; record every answer in plain words; never guess a brand, domain or code.
3. Theme: fetch or propose; build the preview; check contrast (WCAG AA).
4. Write the files; show a one-screen summary of every decision.
5. ✋ Gate: the human approves (or asks for changes → back to step 2 for that part).
6. Commit the docs to the project's main branch (after approval).

## Never
- Write a roadmap row that holds several usable outcomes each worth an iteration — slice it
  by the split guide (constitution §8.4); and never a row for a small piece of another
  feature — it goes in that feature's row.
- Write app code, install packages or create apps — the setup iteration does that.
- Invent brand colours, logos, domains or a product code.
- Overwrite an existing decision without asking.
