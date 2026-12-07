---
name: postgres-local
description: "Run Postgres for local development in Docker — one service in docker-compose.local.yml with a dev and a test database, a free host port, a data volume, a health check, and root scripts db:up / db:down / db:reset. Apps run on the machine (pnpm dev), not in Docker. Use once when a project first needs a database (e.g. Iteration 0, after turborepo-setup); never for staging or production."
---

# Postgres — local database in Docker

Follows `postgres-typeorm-guidelines.md` and `typescript-guidelines.md` §11 (env). Local
development and tests only — servers are not part of this skill. Steps only.

## How it runs
```
your machine
├─ Docker:   postgres container — <name> (dev) and <name>_test (route tests)
└─ pnpm dev: the apps, connecting to localhost:<port>
```

## Inputs
- `project.yaml > name` (database names) and `stack.db: postgres`.
- The latest stable Postgres major from Docker Hub (`postgres:<major>-alpine`) — never from
  memory; pin the major.
- A free host port: check what listens (`ss -ltn`); use 5432 only if nothing else does,
  otherwise the next free one (5433, …). A system Postgres often already holds 5432.

## Steps
1. **Check** — Docker and Compose v2 run (`docker compose version`); no `docker-compose.local.yml`
   with a database service exists yet.
2. **Compose file** — root `docker-compose.local.yml` (named `.local` because it is for this
   machine only; a server gets its own file later) with one `postgres` service:
   - image `postgres:<major>-alpine` (pinned major);
   - `POSTGRES_USER`, `POSTGRES_PASSWORD` (local-only values), `POSTGRES_DB=<name>`;
   - host port `<free port>:5432`, bound to `127.0.0.1` only;
   - a named volume for data;
   - a health check (`pg_isready`).
3. **Test database** — `docker/postgres/init/01-test-db.sql` mounted into
   `/docker-entrypoint-initdb.d/`, creating `<name>_test`.
4. **Env** — add to `.env.example`: `DATABASE_URL` and `DATABASE_URL_TEST` with the local
   user, password, port and database names, each with a one-line comment. The real `.env`
   is created by the human from it and never committed.
5. **Root scripts** (all pass `-f docker-compose.local.yml`) — `db:up`
   (`docker compose -f docker-compose.local.yml up -d --wait postgres`), `db:down`
   (`… down`), `db:reset` (`… down -v && … up -d --wait postgres`).
6. **Docs** — add a "Local database" line to the project README: `pnpm db:up`, then `pnpm dev`.
7. **Run** `pnpm db:up`; connect to both databases (`psql "$DATABASE_URL" -c 'select 1'` or
   `docker compose -f docker-compose.local.yml exec postgres psql -U <user> -d <name>_test -c 'select 1'`); `pnpm db:reset`
   works; `pnpm db:down` stops it.

## Using it (builder and qa)
- Before migrations, seeds or route tests: `pnpm db:up` (safe if already running).
- Route tests use `DATABASE_URL_TEST` only, never the dev database.
- If you started the database for a check, leave it as you found it.

## Done when
- `pnpm db:up` starts a healthy container, both databases accept connections on the chosen
  port, `db:reset` gives a clean database, and `.env.example` lists both URLs.

## Never
- Use this compose file or its passwords for a server.
- Expose the port beyond `127.0.0.1`.
- Commit `.env`, or put real data in the local database.
- Use `latest` as the image tag.
