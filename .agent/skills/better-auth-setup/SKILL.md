---
name: better-auth-setup
description: "Set up and use Better Auth in a NestJS API \u2014 install and mount it, its tables and migration, login methods (email + password, Google, email one-time code), session cookies across the project's subdomains, the auth guard plus public-route and current-user decorators, rate limits and tests. Use when stack.auth is better-auth: once for setup, and whenever a feature adds a login method or protects routes."
---

# Auth — Better Auth

Use only when `project.yaml > stack.auth` is `better-auth`. Another auth tool gets its own
skill (e.g. `passport-setup`). Follows `nestjs-guidelines.md` §7. Check the installed Better
Auth version's docs before writing code — APIs change between versions (grounding rule).

## Part A — Setup (once per project)

### Inputs
- Login methods from the locked spec/tech design (e.g. email + password, Google, email OTP).
- `project.yaml > conventions` — names for the public-route and current-user decorators
  (default `@Public()` and `@CurrentUser()`); `stack.email` for sending codes.
- App domains (e.g. dashboard and API subdomains) from `project.yaml > apps`.

### Steps
1. **Check** — no auth module exists yet; read the installed Better Auth version and its
   database-adapter docs for Postgres.
2. **Module** — create `modules/auth/` with the Better Auth instance in one file
   (`auth.config.ts`), reading secrets and URLs from config. Add new env variables to the Zod
   env schema and `.env.example` (secret, base URL, Google client id/secret, trusted origins).
3. **Database** — connect Better Auth to the same Postgres; create its tables through a
   migration the tool generates (Better Auth's CLI or schema output), reviewed like any
   migration. Never let it alter app tables.
4. **Mount** — expose Better Auth's routes under one prefix (e.g. `/auth/*`) in the Nest app,
   following the version's documented NestJS integration.
5. **Login methods** — enable only the designed ones:
   - email + password (password rules from the design);
   - Google OAuth (callback URL from config);
   - email one-time code — send through the project's email service (`stack.email`); codes
     expire; never log the code.
6. **Sessions** — secure, http-only cookies; `SameSite` and cookie domain set so the dashboard
   and API subdomains share the session (e.g. `.example.com`); logout clears it.
7. **Guard + decorators** — a global auth guard: every route needs a session unless marked with
   the public-route decorator; the current-user decorator returns the session user (id, email).
   Export them from `modules/auth/` only.
8. **Rate limits** — sign-up, login and one-time-code requests limited per IP and per account.
9. **Tests** — guard blocks a route without a session; public route works without one;
   current-user returns the right id; one-time code expires; rate limit triggers.
10. **Run** typecheck, lint, tests; sign up and log in locally with each enabled method.

## Part B — Usage (every feature)
- Protected route: nothing to add — the global guard applies.
- Public route: add the public-route decorator, and only if the tech design says public.
- Need the user: take it from the current-user decorator and pass the id to the service.
- Ownership: checked in the service (see `nestjs-guidelines.md` §7.3), not in the auth module.
- New login method: add it in `auth.config.ts`, env vars, migration if needed, tests — through a
  spec and tech design like any feature.

## Done when
- Setup: every designed login method works locally, protected routes reject anonymous
  requests, sessions work across the app's subdomains, tests pass.
- Usage: the route is public or protected exactly as designed.

## Never
- Custom password hashing, token or session code.
- Read the user id from the request body, query or headers you set yourself.
- Log passwords, codes, tokens or cookies.
- Import Better Auth outside `modules/auth/` — other modules use only the guard and decorators.
