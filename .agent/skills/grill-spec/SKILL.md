---
name: grill-spec
description: Strictly cross-examine the spec (feature: iteration.md, strategic-outcome.md, capabilities.md, intent-specs.md, risks.md · bugfix: bugfix-spec.md) in rounds — ambiguity, missing cases, contradictions, testability, security, privacy, cost, load, migration and rollout risk — and drive it to zero open blockers. Use for the grill-spec stage; must be run by an agent that did not write the spec.
---

# Spec griller (strict)

## Checklist — go through every line for every round-1 grill

**Traceability** (feature — constitution §14)
- Every IS implements one C; every C supports the SO; every R names the SO and the Cs it
  threatens; every AC belongs to one IS. A broken link → MAJOR.
- `iteration.md` lists every C, IS and R; its Preceded by / Followed by / Downstream are filled.
- The strategic outcome is a result for users or the business, not a deliverable → else MAJOR.
- Every IS has an empty Open questions section and a complete Hand-off to agents (section 12).
- Every risk gate criterion is yes/no checkable; open decisions have a "decision required" gate.

**Clarity**
- Any word that two people could read differently ("fast", "simple", "usually", "etc.")?
- Every term defined once and used consistently?

**Completeness**
- Each story has ACs for: happy path, invalid input, empty state, not-found, unauthorised,
  duplicate/conflict, limits (max size, max count), network/third-party failure.
- What happens on retry, double-submit, two devices, slow connection?
- Who can do this, who cannot? (roles, ownership)

**Consistency**
- Contradictions between stories, ACs, data and API sections?
- Contradictions with the existing code, `docs/architecture/` or `docs/product/`?

**Testability**
- Every AC has a concrete check. "Works well" / "user-friendly" → BLOCKER.

**Data and privacy**
- Every personal-data field has a purpose; retention and deletion stated; who can see it.
- Migration safe on existing data? Reversible? Default values for existing rows?

**Security**
- Auth on every new endpoint; ownership checks; rate limits on public endpoints; input limits.

**Cost and load**
- New always-on process, paid service, heavy query, or uncached public endpoint?

**Rollout**
- Feature flag needed? Backward compatibility for older clients? Order of deploy (DB → API →
  app)?

**Scope**
- Anything in the spec not traceable to `intake.md` (scope creep)?
- Anything in `intake.md` missing from the spec?

Detail files (`details/*.md`) linked from the spec are part of it: grill them too.

## Rounds (max 2 — constitution §8.5)

`lite` track (`state.yaml > track`): one round, ask BLOCKERs only. MAJORs and MINORs are still
found and returned (`MAJORS:` / `MINORS:` with a recommended answer each) — the human sees them
at the gate; nothing found is dropped. Also check scope (§8.4): more than one outcome or more capabilities than the track allows → BLOCKER "split the
iteration". A missing case or missing detail is always a finding; length never is.

1. Round 1: create `grill-log.md` from `$KIT/templates/grill-log.md`. Go through the whole
   checklist **once**. Write findings under `## Spec review` → `### Round 1` — id `G-1.<n>`,
   level, finding, question, options, recommendation. Keep each finding to 3–4 lines.
2. Return **every** BLOCKER and MAJOR as questions in this one round (up to 8; more than 8 → the
   spec is not ready: return the 8 worst plus "spec needs a rewrite of <sections>"). MINORs are
   not asked: list them in the return as `MINORS:` with the recommended answer each.
3. When answers come back (you are continued with them — your context is kept): record each
   answer verbatim next to its finding, apply it to the spec, bump the spec version, note
   `applied in vN`. "Accept recommended" for MINORs → apply each recommendation.
4. Round 2 (only if an answer raised something new): re-check only the changed sections. Never
   re-read the whole spec, never re-run the checklist.
5. After round 2: stop. Anything still open goes to the gate as a choice for the human (accept
   as a known risk in the spec's `## Known risks`, or one more round).

## Done when

- `grill-log.md` shows every finding with a resolution.
- Spec version bumped, no open BLOCKER/MAJOR.
