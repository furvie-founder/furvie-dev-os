---
name: write-iteration
description: Write the iteration's anchor documents from an intake — iteration.md (what, why, version, before/after, downstream, the C/IS/R list) and strategic-outcome.md (SO-001, the outcome for users or the business). Use in the intake stage of the feature workflow, after write-intake.
---

# Iteration doc and strategic outcome

Outputs: `iteration.md` from `$KIT/templates/iteration.md` and `strategic-outcome.md` from
`$KIT/templates/strategic-outcome.md`, both in the iteration folder.

## Steps

1. Read `intake.md`, `state.yaml` (version, feature, type), `docs/product/roadmap.md`, and — for an
   upgrade — the earlier version's `iteration.md` and `strategic-outcome.md`.
2. **iteration.md** — the anchor every other file must agree with:
   - Metadata: version, type, feature, **Preceded by** (the previous iteration in the roadmap),
     **Followed by** (next planned, or "none yet"), **Upgrades** (earlier version of this feature).
   - What it delivers and why now — 2–4 sentences each, from the intake.
   - The "In this iteration" table: leave rows as placeholders (`C-001 <name>`) — the spec stage
     fills ids. Name the capabilities you expect, in plain words.
   - **Scope** (constitution §8.4): more than one usable outcome, or more than 2 (`lite`) / 4
     (`full`) capabilities → stop before writing the outcome and
     return a split proposal: the first slice for this iteration (recommended) and the new
     roadmap rows for the rest, with ids, titles and size. (Intake checks this first; this is
     the second look, once the capabilities are named.)
   - Out of scope (from the intake) and **Downstream**: what depends on this shipping, what comes
     after.
3. **strategic-outcome.md** — `SO-001`:
   - "When we succeed": a result for users or the business that could be told to a board — not
     a feature being finished.
   - Signals with today / target / how measured. Unknown numbers → open question, never invented.
   - For an upgrade: carry the earlier version's outcome forward and say what this iteration adds.
4. Anything only the human can decide (outcome wording, targets, what follows) → return as a
   question with options and a recommendation.

## Done when

- Both files filled; the outcome is a result, not a deliverable; nothing contradicts the intake.
