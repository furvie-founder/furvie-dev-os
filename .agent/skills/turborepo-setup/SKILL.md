---
name: turborepo-setup
description: "Create a pnpm + Turborepo monorepo once — workspace, turbo tasks, Node LTS pinned in .nvmrc, shared TypeScript and ESLint config package, shared types package, root scripts — and fill project.yaml > commands. Use once when a project's repo has no workspace yet (e.g. Iteration 0); never on an existing monorepo."
---

# Turborepo — set up a monorepo

Follows `typescript-guidelines.md`. Creates the workspace only; apps are added later by their
own setup skills (`nestjs-setup-app`, a Next.js setup skill). Steps only.

## Inputs
- `project.yaml > apps` — every app and package path, and its `kind`.
- `conventions.types_package` (e.g. `@furvie/types`) — its scope is the workspace scope.
- The current Node **Active LTS** major (from https://nodejs.org/dist/index.json, first entry
  with `lts` set, or `nvm ls-remote --lts`), the installed pnpm version (`pnpm --version`), and
  the latest stable versions of turbo, typescript, eslint, zod (`pnpm view <pkg> version`) —
  never from memory.

## Steps
1. **Check** — no `pnpm-workspace.yaml` or `turbo.json` yet; read the existing root files
   (README, .gitignore) so nothing is overwritten. Confirm the local Node is the LTS major
   (`nvm use`); if not, stop and tell the human to install it (`nvm install --lts`).
2. **Node version** — `.nvmrc` with the LTS major (e.g. `26`); root `package.json`
   `engines.node` set to the same major (`>=26 <27`). Every app and CI uses this file.
3. **Root `package.json`** — `private: true`; `packageManager: "pnpm@<installed>"`; root
   scripts that run through turbo: `dev`, `build`, `lint`, `typecheck`, `test`. Exact versions
   only (no `^`).
4. **Workspace** — `pnpm-workspace.yaml` with `apps/*` and `packages/*`.
5. **Turbo** — `turbo.json` tasks: `build` (depends on `^build`, outputs `dist/**`, `.next/**`
   excluding `.next/cache/**`), `lint`, `typecheck` and `test` (depend on `^build`), `dev`
   (`cache: false`, `persistent: true`).
6. **`packages/config`** (`<scope>/config`) — `tsconfig.base.json` with `strict: true` and the
   rules in `typescript-guidelines.md` §5; one shared ESLint flat config enforcing the
   guideline rules a linter can check (no default exports, import order, no unused imports,
   no `any` without a comment, no floating promises). Apps extend these; none copy them.
7. **`packages/types`** (`<scope>/types`) — Zod as its only dependency; `src/index.ts` as the
   single public entry (the only barrel allowed, §4); builds to `dist/` with type declarations;
   its own `lint`, `typecheck`, `test` scripts.
8. **Root files** — `.gitignore` (node_modules, dist, .next, .turbo, coverage, `.env*` except
   `.env.example`); an empty `.env.example` with a comment on how it is used.
9. **Commands** — fill `project.yaml > commands` with the real root scripts:
   `install: pnpm install`, `lint: pnpm lint`, `typecheck: pnpm typecheck`,
   `test: pnpm test`, `dev: pnpm dev`.
10. **Run** `pnpm install`, then `pnpm lint`, `pnpm typecheck`, `pnpm test` and `pnpm build`
    from the root — all pass (packages with no tests yet pass with "no tests").

## Done when
- A fresh clone runs `nvm use && pnpm install` and every root script passes;
  `project.yaml > commands` holds commands that really run; `<scope>/types` and
  `<scope>/config` are importable by an app.

## Never
- Create the apps themselves (that is their own setup skill).
- Use `^` or `~` version ranges, or install a package the steps don't need.
- Use a non-LTS (odd-numbered or "Current") Node version.
- Put logic in `packages/config`, or more than one public entry in `packages/types`.
- Commit `.env` files.
