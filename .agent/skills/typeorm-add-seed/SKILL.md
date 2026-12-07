---
name: typeorm-add-seed
description: "Add seed data that is safe to re-run \u2014 reference data the app needs (e.g. badge definitions) or local test data (fake owners and pets). Use when a task needs fixed reference rows or test data for development and end-to-end tests."
---

# Database — scaffold a seed

Follows `postgres-typeorm-guidelines.md` §3. Steps only.

## Inputs
- The task: which data, reference or test, and the tech-design rows it relies on.

## Steps
1. **Check** — read existing seeds in `database/seeds/` and how they run (script in
   `package.json`). Confirm the table exists and the data is in the spec or tech design.
2. **Choose the kind**
   - **Reference seed** (`database/seeds/reference/`): data the app needs in every
     environment, e.g. badge definitions. Each row has a stable natural key (`key: 'founding-fur'`).
   - **Test seed** (`database/seeds/test/`): fake owners, pets and codes for local development
     and end-to-end tests. Clearly fake data (`@example.com` emails, made-up names).
3. **Write it idempotent** — upsert by the stable key (insert or update), never plain insert;
   running it twice gives the same result.
4. **Guard test seeds** — the test seed refuses to run unless the environment is local or test
   (check the config, exit with a clear message otherwise).
5. **Run twice locally** — confirm no duplicates and no errors.

## Done when
- Seeds run twice with the same result; test seeds refuse to run outside local/test.

## Never
- Real personal data in seeds.
- Test seeds that can run in production.
- Seeds that depend on generated ids instead of stable keys.
