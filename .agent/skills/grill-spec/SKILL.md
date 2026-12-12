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

## Rounds (lean-delivery §4 — no fixed number)

`lite` track (`state.yaml > track`): ask BLOCKERs only; MAJORs and MINORs are still found and
returned (`MAJORS:` / `MINORS:` with a recommended answer each) for the gate — nothing found is
dropped. Also judge size (lean-delivery §2) both ways: clearly separate usable outcomes, each worth its own
iteration → a finding with a split proposal and "keep whole"; a split already made that left a
slice too small to be worth an iteration → a finding recommending a merge. A medium,
single-outcome spec is never a size finding. A missing case or missing detail is always a finding; length never is.

1. Round 1: create `grill-log.md` from `$KIT/templates/grill-log.md`. Go through the whole
   checklist **once**. Write findings under `## Spec review` → `### Round 1` — id `G-1.<n>`,
   level, finding, question, options, recommendation. Keep each finding short.
2. Return **every** BLOCKER and MAJOR as questions in this one round, grouped and ordered by
   severity, each with a recommendation. MINORs are not asked: list them as `MINORS:` with the
   recommended answer each.
3. When answers come back (you are continued with them — context kept): record each answer
   verbatim next to its finding, apply it to the spec, bump the spec version, note
   `applied in vN`. "Accept recommended" → apply each recommendation.
4. Next round only if an answer raised something new: re-check only the changed sections.
   Never re-read the whole spec, never re-run the checklist.
5. After the answers: all resolved → done; still open → continue only on those; an answer that contradicts another answer, the spec or the code → one round on just that (lean-delivery §4). Report per round: findings opened / closed. Stop when no BLOCKER/MAJOR is open. If a round
   opens about as many as it closes, say so — the orchestrator asks the human how to go on.

## Done when

- `grill-log.md` shows every finding with a resolution.
- Spec version bumped, no open BLOCKER/MAJOR.
