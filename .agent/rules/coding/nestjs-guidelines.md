# NestJS guidelines

Generic standards for any NestJS API. Loaded for every task that touches a NestJS app, on top
of `typescript-guidelines.md`; database rules are in `postgres-typeorm-guidelines.md`. One line per rule; steps
live in skills.

Project-specific choices are never written here. They come from the project's
`.agent/project.yaml`:
- `apps` — which app is the API (`kind: nestjs`) and its path.
- `stack` — tool per job: `validation`, `auth`, `storage`, `email`… Each tool has its own skill
  named after it (e.g. `better-auth-setup`, `r2-upload`); use the one the project lists.
- `conventions` — names that differ per project: shared types package, public-route
  decorator, current-user decorator, error-code style.

Examples use a pet app only as illustration.

## 1. Folder layout (inside the API app's `src/`)
```
main.ts                 bootstrap only
app.module.ts           wires modules
config/                 env schema (Zod) + config service
common/                 shared errors, guards, decorators, pipes, logger, pagination
database/               data source, migrations/, seeds/
modules/<name>/         one folder per domain area (plural: pets, codes)
  <name>.module.ts
  <name>.controller.ts
  <name>.service.ts
  <name>.repository.ts
  <name>.mapper.ts
  entities/<entity>.entity.ts
  <name>.schemas.ts     request schemas used only by this module (shared ones live in the types package)
  *.spec.ts             tests next to the file they test
```

## 2. Layers
1. Controller: HTTP only — route, params, calls one service method, returns a mapped response.
   No logic, no database access.
2. Service: business rules and ownership checks. Calls repositories and other modules'
   exported services.
3. Repository: the only place that runs queries. Returns entities to its own service only.
4. Mapper: entity → response type. Services return mapped data to controllers.

## 3. Module boundaries
1. A module exposes only what it lists in `exports` — normally its service.
2. Another module uses it by importing the module and calling the exported service.
3. Never import another module's repository, entities, mapper or internal files.
4. Shared helpers go in `common/`, never copied between modules.
5. No circular module dependencies; if two modules need each other, the design is wrong —
   raise it in the tech design.

## 4. API design
1. Paths are plural nouns: `/pets`, `/pets/:id`. Sub-resources nest: `/pets/:id/photos`.
   Public (no-login) routes are grouped under one prefix (e.g. `/public/…`).
2. Status codes: 200 read/update, 201 create, 204 delete, 400 invalid input, 401 not logged in,
   403 not allowed, 404 not found (also for "exists but not yours"), 409 conflict,
   422 rule broken, 429 rate limited.
3. One error format everywhere: `{ "error": { "code": "PET_NOT_FOUND", "message": "…", "details": … } }`.
4. Lists are paginated with a maximum page size; never return unbounded lists.
5. Only endpoints listed in the locked tech design exist.

## 5. Validation
1. Every body, param and query is validated before it reaches a service; reject unknown fields
   (with Zod: `z.strictObject()`).
2. Limits are part of the schema: string lengths, array sizes, number ranges.
3. Use the validation tool in `stack.validation` through Nest's built-in
   `StandardSchemaValidationPipe`, registered once as `APP_PIPE` — never validate by hand inside
   services, and no extra validation package (no `nestjs-zod`).
4. No DTO classes: routes use the schemas directly (`@Body({ schema })`,
   `@Param('id', { schema })`, and the same for query) and the type comes from `z.infer`.
   Check the installed Nest version's docs for the exact signatures.
5. If the project has a shared types package (`conventions.types_package`), request schemas
   live there so the frontend reuses them.
6. Path and query values are strings: convert with the schema (`z.coerce.number()`); booleans
   from query strings use `z.stringbool()`, never `z.coerce.boolean()`.

## 6. Mapping
1. One explicit mapper function per response shape: `toPetResponse()`, `toPublicPet()`.
2. Never return an entity from a controller.
3. Public responses list every field explicitly — no spreading entities.

## 7. Auth
1. Every route requires a logged-in user by default; open routes are explicitly marked with the
   project's public-route decorator (`conventions.public_decorator`).
2. The current user comes from the project's current-user decorator
   (`conventions.current_user_decorator`) — never from the request body or query.
3. Every read or write of user-owned data checks ownership in the service; "not yours" returns
   404, not 403, so ids can't be probed.
4. Never write custom password hashing, token or session code — use the auth tool in
   `stack.auth` and follow its skill (e.g. `better-auth-setup`).
5. Rate limits on login, sign-up and one-time-code endpoints.
6. Auth code lives in one module (e.g. `modules/auth/`); other modules use only its guard and
   decorators, so the auth tool can be replaced without touching them.

## 8. Public endpoints
1. Rate limited.
2. Return only public fields (see §6.3).
3. Send cache headers that match how fresh the data must be; purge or shorten when data
   changes.

## 9. Reliability
1. Timeouts on every external call (email, storage, third parties).
2. No slow work inside a request (large image processing, bulk email) — queue or background it.
3. Two probes: `GET /health` — the process is alive, never touches the database; `GET /ready` —
   it can serve (database and other hard dependencies reachable). Both public and not rate limited.
4. Config is validated at startup (see `typescript-guidelines.md` §11).

## 10. NestJS pitfalls
1. Never `import type` a class that is injected — the constructor's types are read at run time,
   and the app stops with "Nest can't resolve dependencies". Check auto-fixers did not change it.
2. A POST that creates nothing (sign-in, actions) returns 200 with `@HttpCode(200)`; a DELETE
   with no body returns 204 with `@HttpCode(204)`.
3. Declare fixed routes (`/pets/search`) before parameter routes (`/pets/:id`).
4. No `@Global()` feature modules and no catch-all `SharedModule`.
5. Global guards, pipes and filters are registered as `APP_GUARD` / `APP_PIPE` / `APP_FILTER`
   providers, not `app.useGlobal*()`, so tests see them; app setup that must also run in tests
   lives in one `configureApp(app)` called by `main.ts` and the tests.
6. The global exception filter handles `HttpException` first, so a 400, 401 or 404 never
   becomes a 500.
7. Guards read metadata with `reflector.getAllAndOverride(KEY, [handler, class])`.
8. No `CacheInterceptor` on routes whose answer differs per user.
9. CORS lists its allowed origins and sets `credentials: true`; never `origin: true`.
10. Never block the event loop: CPU-heavy work goes to a queue worker or `worker_threads`.
11. Run the app through the Nest CLI or `tsc`, never `tsx` (it drops decorator metadata).

## 11. Later: CQRS and domain events
Not used in v1. When a feature needs them: add `commands/`, `queries/` or `events/` folders
inside that one module, keep the controller → service entry point, and record the change in
the tech design. Other modules stay unchanged.
