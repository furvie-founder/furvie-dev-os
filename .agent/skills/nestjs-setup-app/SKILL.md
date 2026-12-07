---
name: nestjs-setup-app
description: "Create the NestJS API app skeleton once \u2014 folder layout, Zod-validated config, global validation pipe, standard error format, structured logger with request id, /health and /ready, TypeORM connection with migration scripts (run at deployment, not on start), and Vitest setup. Use once when a project's API app is first created (e.g. Iteration 0); never on an existing app."
---

# Backend — set up a NestJS app

Creates the structure that `nestjs-guidelines.md` (§1 layout, §4 error format, §5 validation,
§9 reliability) and `postgres-typeorm-guidelines.md` (§1–2 database and migrations) describe. Steps only.

## Inputs
- `project.yaml > apps` — the API app's name and path (`kind: nestjs`).
- `project.yaml > stack` (`validation`, `orm`, `db`) and `conventions` (types package, error
  code style).
- Package manager and workspace setup already in the repo (monorepo root).

## Steps
1. **Check** — the app folder does not exist yet (or is empty). Read the root `package.json`,
   workspace config and `tsconfig` to match the monorepo's conventions.
2. **Create the app** with the Nest CLI through pnpm at the app path
   (`pnpm dlx @nestjs/cli new <app> --package-manager pnpm --skip-git --no-observe` — check the
   installed CLI's flags first); strict TypeScript, extending the shared tsconfig. Never npm or
   npx in this repo, and no NestJS Observe (monitoring is a deployment decision).
3. **Folders** — `src/config/`, `src/common/`, `src/database/{migrations,seeds}/`,
   `src/modules/`, exactly as in `nestjs-guidelines.md` §1. Remove the CLI's sample
   controller/service.
4. **Config** — `@nestjs/config` with `config/env.schema.ts` (Zod) listing every variable the
   app needs now (port, database URL, app URLs), `z.coerce` for numbers; typed config service;
   the app refuses to start on missing/invalid env. Other modules read config through their
   `forRootAsync({ inject: [ConfigService], useFactory })`, never `process.env` at import time.
   Add each variable to `.env.example`.
5. **Validation** — register Nest's built-in `StandardSchemaValidationPipe` once as `APP_PIPE`
   (`nestjs-guidelines.md` §5); no extra validation package.
6. **Errors** — `common/errors/`: base app error with `code`, typed error classes
   (NotFound, Forbidden, Conflict, Validation, RateLimited), and one global exception filter
   that outputs `{ "error": { "code", "message", "details" } }` and never leaks stack traces.
7. **Logger** — JSON logs to stdout (`ConsoleLogger({ json: true, redact: [...] })`, one
   `Logger` per class with structured params); request-id middleware that sets an id per request and adds
   it to every log line and the response header; redact personal data and secrets.
8. **Database** — TypeORM data source in `database/` reading the URL from config;
   `synchronize: false`; `migrationsRun: false` — migrations from `database/migrations` run in the
   deployment stage, each in a transaction. Add generate / run / revert scripts to `package.json`;
   the run script is the deployment's migrate step.
9. **Health and readiness** — with `@nestjs/terminus`: `GET /health` (liveness: the process is
   up, no database) and `GET /ready` (readiness: checks the database, 503 when it is down). Both
   public, `@SkipThrottle()`, outside any global prefix. `TerminusModule.forRoot({
   gracefulShutdownTimeoutMs })` so a shutting-down app reports not ready before it stops.
10. **Security basics** — CORS lists the project's own app origins from config with
    `credentials: true`; `helmet`; CSRF protection when sessions use cookies; body size limit.
11. **Rate limiting** — `@nestjs/throttler` with its guard registered after the auth guard, so
    limits can be per user (`getTracker`: user id, else IP); shared storage (Redis) when more
    than one instance runs; `trust proxy` set when behind a proxy.
12. **Shutdown** — `app.enableShutdownHooks()`; behind a load balancer set
    `server.keepAliveTimeout = 65_000` and `server.headersTimeout = 66_000`.
13. **OpenAPI** — `@nestjs/swagger` document built from the validation schemas, served at a
    docs path; it is the API contract the frontend uses.
14. **Tests** — Vitest config for the app; tests for `/health` and `/ready` and one for the
    error filter's output shape.
15. **Docker** — a `Dockerfile` for the app if `project.yaml` says it runs in Docker (do not
    deploy anything).
16. **Run** install, typecheck, lint, unit tests; run the migrations with the run script, then
    start the app against the local database.

## Later — background jobs (when a feature first needs them)
- BullMQ jobs set `attempts` and `backoff`, are safe to run twice, use a `jobId` derived from
  the work (`welcome-email:<userId>`), and set `removeOnComplete` / `removeOnFail`.
- `@OnEvent()` listeners use `{ suppressErrors: false }` where the sender must know of a
  failure — or the work becomes a queued job.
- `@Cron()` jobs run on one instance only (`@nestjs/locks`) and set their `timeZone`.

## Done when
- The app starts locally, `/health` returns ok; `/ready` returns ok with the database up and
  503 without it; a
  missing env variable stops startup with a clear message, and typecheck/lint/tests pass.

## Never
- `synchronize: true`.
- Leave the CLI sample code.
- Hard-code URLs, ports, credentials or domains — config only.
