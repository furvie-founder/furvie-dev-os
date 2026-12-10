---
name: write-tech-design
description: Turn a locked spec into tech-design.md — data, backend structure, API, each item traced to an acceptance criterion, and the change marked BIG or SMALL. Use for the tech-design stage of feature and bugfix workflows, only when the iteration touches architecture.
---

# Write tech design

Output: `docs/iterations/<version-id>/tech-design.md` from `$KIT/templates/tech-design.md`.
Definitions of architecture, BIG and SMALL: constitution §13.

**Size** (constitution §8.4): at most 120 lines (`lite` track — SMALL only; anything BIG → stop
and ask the human to switch to `full`) or 350 lines (`full`). Number every section (`## 2.`,
`### 2.1`) — tasks cite them by number in `design_refs`, and only the cited sections reach the
builder. Tables and short bullets, no prose that repeats the spec, no code beyond signatures.
Detail that is needed but long (full env lists, error tables, config, migration steps, contracts)
→ `details/<topic>.md`, linked from its section; it has no cap (constitution §8.4).

## Steps

1. Read the locked spec (`intent-specs.md` + `capabilities.md`, or `bugfix-spec.md`), `grill-log.md`, `project.yaml`, project rules, and the
   `docs/architecture/` files the change touches, and the `$KIT/rules/coding/` guidelines for the
   project's stack (tables follow `postgres-typeorm-guidelines.md` §1: UUID keys, timestamps,
   indexes, unique rules; endpoints follow `nestjs-guidelines.md` §4). Look at the existing code in those areas
   (Grep/Glob) so names and placement match what is there.
2. Fill the template — only the sections the change needs; write "no change" for the rest:
   - **Data** — tables, fields (type, nullable, default), relations, delete rules, indexes,
     personal data and its purpose, migration notes for existing rows (defaults, backfill,
     reversible or not).
   - **Backend structure** — new or changed modules, controllers, services, jobs, integrations:
     what each does and where it lives.
   - **API** — method, path, auth (who may call it), request, response, errors.
   - **Traceability** — every item above links to at least one acceptance criterion (`AC-n`).
     An item no AC needs → remove it. An AC that needs something not designed → add it.
3. **Size** — mark each item BIG or SMALL (§13), then the whole design: BIG if any item is BIG.
   Unsure → BIG. Give the one-line reason.
4. Follow the project rules and the patterns already in the code. Anything that needs a human
   choice (naming, a new service or cost, a trade-off) → return it as a question with options
   and a recommendation; never decide it.
5. Version `v1`, `Status: DRAFT`. Review answers produce `v2`, `v3`…

## Done when

- Every item traces to an AC, every AC that needs architecture is covered.
- Size is marked per item and overall, with a reason.
- No open decision is hidden in prose — all are in `## Open questions`.
