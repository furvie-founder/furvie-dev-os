# TypeScript guidelines

Standards for every app in every project. Always loaded for coding tasks, together with the
framework files (e.g. `nestjs-guidelines.md`, `postgres-typeorm-guidelines.md`). One line per rule; the
how-to steps live in skills. QA checks code against these rules.

Paths, app names, package names and tool choices come from the project's `.agent/project.yaml`
(`apps`, `stack`, `conventions`) — never hard-code them. Examples below use a pet app only as
illustration.

## 1. Grounding — look before you write
1. Read every file you will change, and one existing file that does the same kind of thing.
2. Check `package.json` for installed packages and versions before using any API.
3. Never guess: import paths, file names, function names and signatures, package APIs,
   env variable names, database columns, script names. Open the file and confirm.
4. If something does not exist, say "not found" and stop or raise a spec gap. Never invent it
   to make code compile.
5. When two ways are possible, follow the existing pattern in the codebase and note it.
6. Report honestly: a check you did not run is "not run", never "passing".

## 2. Naming
1. Files and folders: kebab-case — `pet-profile.service.ts`.
2. Classes, types, interfaces, enums: PascalCase. Functions and variables: camelCase.
   Constants: UPPER_SNAKE_CASE.
3. Booleans read as questions: `isPublic`, `hasPhoto`, `canEdit`.
4. Names say what, not how: `findPetByCode`, not `getData2`.
5. No abbreviations except well known ones (`id`, `url`, `dto`, `api`).

## 3. Imports and exports
1. Named exports only. No default exports, except where a framework requires one.
2. Use `import type { … }` for type-only imports — except a class that is injected by a
   framework (NestJS providers): import it as a value, or dependency injection breaks.
3. Path aliases (`@/…`) across folders; relative imports (`./`) only inside the same folder.
   Never `../../..`.
4. Import order, one blank line between groups: external packages → workspace packages
   (`@<scope>/…`) → app aliases (`@/…`) → relative.
5. No circular imports.
6. Across packages, import only from the package's public entry (e.g. `@<scope>/types`), never
   from its internal files.
7. Remove unused imports.

## 4. Barrel files (`index.ts`)
1. Allowed only as a shared package's public entry (e.g. `packages/types/src/index.ts`).
2. Never inside apps — no `modules/pets/index.ts`. Import the file directly.
3. A barrel only re-exports; no logic in it.

## 5. TypeScript
1. `strict` on. No `any` without a comment saying why; prefer `unknown` + narrowing.
2. No non-null assertion `!` without a comment saying why.
3. Explicit return types on exported functions and public methods.
4. Types come from the validation schemas (`stack.validation`) where a schema exists (with Zod:
   `z.infer`), never duplicated by hand.
5. No `@ts-ignore`; `@ts-expect-error` only with a reason.

## 6. Async
1. Every promise is awaited, returned or explicitly handled — no floating promises.
2. Do not mix `.then()` chains with `await` in the same function.
3. Run independent async work in parallel (`Promise.all`), dependent work in sequence.

## 7. Dates, ids, numbers
1. Store and send dates as UTC ISO strings; convert to local time only for display.
2. IDs are UUID strings. Public codes are separate from database ids.
3. No floating-point maths for anything that must be exact.

## 8. Errors and logging
1. Never swallow an error (`catch {}` with nothing inside is forbidden).
2. Throw the app's standard error types; never throw plain strings.
3. Structured logs (object with fields), with a request id where one exists.
4. Never log personal data, passwords, one-time codes, tokens, cookies or full request bodies.

## 9. Size and structure
1. One job per file; one class per file.
2. Files under ~300 lines, functions under ~40 lines — split when bigger.
3. Max 3 levels of nesting; return early instead.
4. No magic numbers or strings — named constants.

## 10. Comments and clean-up
1. Comments explain why, not what.
2. No commented-out code, no dead code, no leftover `console.log` / debug output.
3. `TODO` only with an iteration id: `// TODO(FID-0.1.0-owner-login): …`.

## 11. Env variables and secrets
1. Real values only in git-ignored `.env` files.
2. Every variable listed in `.env.example` with a placeholder and a one-line comment; update it
   in the same task that adds the variable.
3. Validate all env variables at startup with the validation tool (`stack.validation`); missing or invalid → the app does not start.
4. Read settings only through the app's config module, never `process.env` scattered in code.
5. Secrets never appear in code, logs, commits, tests or error messages.

## 12. Security and privacy
1. Validate every input at the boundary; never trust the client.
2. Personal data only when the spec names it and its purpose.
3. Public outputs list their fields explicitly; private fields never leak by default.
4. No user input in file paths, storage keys, SQL or shell commands.

## 13. Testing
1. Every acceptance criterion has at least one test; every designed error case has a test.
2. Unit tests with `stack.test_unit`, end-to-end journeys with `stack.test_e2e` — each tool has
   its own skill (e.g. `vitest-write-unit`, `playwright-write-e2e`).
3. Unit tests never call real network, email, storage or third-party services — fake them.
4. Test files sit next to the code: `pets.service.spec.ts`.
5. Test names describe behaviour: "returns 404 when the pet belongs to another owner".
6. Must be covered: business rules, ownership checks, validation, mappers. Do not chase 100%.

## 14. Dependencies
1. Add a package only with a reason written in the task notes.
2. Pin exact versions; no two packages doing the same job.
3. Prefer what the project already uses.
