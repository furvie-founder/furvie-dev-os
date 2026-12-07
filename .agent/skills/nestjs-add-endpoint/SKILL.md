---
name: nestjs-add-endpoint
description: "Add one route to an existing backend feature \u2014 schema, controller method, service method with ownership check, mapper output, designed errors, tests; plus rate limit and cache headers for public routes. Use when a task adds a single endpoint such as PATCH /pets/:id/visibility."
---

# Backend — scaffold an endpoint

Follows `typescript-guidelines.md` and `nestjs-guidelines.md` (§4, §5, §6, §7, §8). Steps only.

## Inputs
- The task and the tech-design entry for this endpoint: method, path, auth (public or
  logged-in), ownership rule, request, response, errors, rate limit and caching if public.

## Steps
1. **Check** — the endpoint is in the locked tech design and does not already exist. Read the
   feature's controller, service, repository and mapper first.
2. **Schema** — add or reuse the request schema (shared types package if the project has
   one); bind it on the route (`@Body({ schema })` …) — no DTO class.
3. **Service method** — rules, ownership check ("not yours" → not found), designed errors,
   returns mapped data.
4. **Repository method** — only if a new query is needed; confirm an index exists for the
   lookup (else it must be in the tech design → spec gap if not).
5. **Controller method** — route and method as designed, schemas, current-user decorator, status code.
6. **Public routes only** — public-route decorator, rate limit, cache headers per the design, response
   uses the public mapper.
7. **Tests** — happy path, each designed error, ownership, invalid input rejected; for public
   routes also "private fields are absent".
8. **Run** typecheck, lint and unit tests.

## Per-endpoint checklist
| Check | |
| --- | --- |
| Method + path as designed | ☐ |
| Auth: public or logged-in as designed | ☐ |
| Ownership check | ☐ |
| Input validated (body, params, query) | ☐ |
| Response through a mapper | ☐ |
| Every designed error returned with its code | ☐ |
| Public: rate limit + cache headers + public mapper | ☐ |
| Tests for all of the above | ☐ |

## Done when
- Every checklist line is ticked and checks pass.

## Never
- Add an endpoint that is not in the locked tech design.
- Read the user id from the body or query.
- Return 403 for another user's record (use not found).
