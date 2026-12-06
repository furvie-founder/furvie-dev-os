---
name: review-tech-design
description: Strictly review a BIG tech-design.md against the locked spec — everything traces to an acceptance criterion, nothing needed is missing, data/API/auth risks found — in rounds, logged in grill-log.md. Use for the review-tech-design step; only for BIG designs; must be run by an agent that did not write the design.
---

# Tech design review (strict)

Log into the iteration's existing `grill-log.md`, under `## Tech design review` (no separate file).
Definitions of BIG and SMALL: constitution §13.

## Checklist

**Traceability**
- Every table, field, module, endpoint, job or integration traces to an AC. Untraced → MAJOR
  (scope creep).
- Every AC that needs architecture is covered. Missing → BLOCKER.

**Data**
- Types, nullability, defaults, relations and delete rules stated. Indexes for the queries the
  spec implies.
- Personal data: each field has a purpose, who can see it, how long it is kept.
- Migration: safe on existing rows, defaults or backfill given, reversible or the loss stated.
  A destructive migration without a stated plan → BLOCKER.

**Backend structure**
- Each new module, controller, service or job has one clear job; nothing duplicates something
  that already exists in the code.

**API**
- Every endpoint: auth, ownership check, input limits, errors, rate limit if public.
- A changed contract: who calls it today, and how they keep working.

**Auth, roles, permissions**
- Who can do what, stated per role; no path that skips the check.

**Size**
- Is the BIG/SMALL marking right? Anything marked SMALL that is BIG under §13 → MAJOR.

**Consistency**
- Matches the locked spec, `docs/architecture/` and the existing code. Contradiction → MAJOR.

## Rounds

1. Findings go under `## Tech design review` → `### Round <n>`, id `T-<round>.<n>`, level
   (BLOCKER / MAJOR / MINOR), finding, question, options, recommendation.
2. Return the top 5 by severity as questions. The rest wait for the next round.
3. Answers: record each verbatim, apply it to `tech-design.md`, bump its version, note
   `applied in vN`.
4. Next round re-checks only changed sections and still-open findings.
5. Stop when no BLOCKER/MAJOR is open and every MINOR is answered or accepted as a known risk
   (listed in the design's `## Known risks`).

## Done when

- Every finding has a resolution; no open BLOCKER/MAJOR; design version bumped.
