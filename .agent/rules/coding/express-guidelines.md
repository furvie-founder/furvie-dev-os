# Express guidelines

Generic standards for small Node HTTP servers built on Express (e.g. MCP servers, webhooks,
tiny services). Loaded for every task that touches an Express app, on top of
`typescript-guidelines.md`. For a full API with a database and many features, use NestJS
instead (`nestjs-guidelines.md`). One line per rule; steps live in skills.

Project-specific choices come from `.agent/project.yaml` (`apps` with `kind: express`,
`stack`, `conventions`) — never written here.

## 1. Folder layout (inside the app's `src/`)
```
main.ts            start the server only: read config, build app, listen, graceful shutdown
app.ts             builds and returns the Express app (no listen) — tests import this
config.ts          env schema (Zod), parsed once at start; fail fast on bad env
routes/<name>.ts   one router per prefix (e.g. health, auth, mcp)
middleware/        auth, error handler, request logging
lib/               plain functions with no Express types (business logic lives here)
```

## 2. Routes
1. Every route lives under its own prefix (`/brand/...`), so several services can share one domain.
2. Handlers are thin: parse input, call a `lib/` function, send the result. No logic in handlers.
3. `lib/` functions never receive `req` or `res`, so they are testable without HTTP.
4. A `GET <prefix>/health` route returns version info and needs no auth.

## 3. Validation
1. Validate body, query and params with Zod (`stack.validation`) at the route edge; types come from the schemas.
2. Use strict schemas (`z.strictObject()`); unknown fields are a 400.
3. Never trust headers for identity except the auth middleware's checked result.

## 4. Errors
1. One error-handling middleware, registered last; handlers `throw` or `next(err)`, never send ad-hoc error shapes.
2. Error response shape: `{ error: { code, message } }`; `code` follows `conventions.error_code_style`.
3. Unknown errors → 500 with a generic message; the stack goes to the log, never the response.
4. Async handlers: rely on Express 5's promise handling, or wrap them; a rejected promise must reach the error handler.

## 5. Security
1. Secrets come only from env (`config.ts`); never logged, never in responses.
2. Compare tokens and passwords in constant time (`crypto.timingSafeEqual` on equal-length hashes).
3. Store API tokens hashed (SHA-256), never in plain text.
4. `app.disable("x-powered-by")`; set `trust proxy` only when behind a known reverse proxy.
5. Set a body size limit on `express.json()`.
6. Rate-limit sign-in and other guessable routes.

## 6. Reliability
1. Handle `SIGTERM`: stop accepting connections, finish in-flight requests, then exit.
2. Log one line per request (method, path, status, ms) — no bodies, no auth headers.
3. Load read-only data once at start; never re-read files per request.

## 7. MCP servers on Express
1. Use the official MCP TypeScript SDK and its Express helpers; check the installed SDK version's docs for exact names.
2. Read-only servers run the HTTP transport stateless (no sessions), so they need no sticky routing.
3. Tools and resources are defined in `lib/`, shared by the stdio and HTTP entry points.
4. Every tool has a Zod input schema and a short, specific description; outputs are stable JSON.
5. Auth failure returns 401 with `WWW-Authenticate` pointing at the protected-resource metadata, per the MCP authorization spec.

## 8. Tests
1. Route tests use Vitest + supertest against `app.ts` (no real port).
2. MCP tools are tested through an SDK client on an in-memory transport, not over the network.
3. Every protected route has an accepted and a rejected auth test.
