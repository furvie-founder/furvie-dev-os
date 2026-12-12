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
   - **Size** (lean-delivery §2): now that the capabilities are named, look again. If they
     hold clearly separate usable outcomes, each worth an iteration on its own (lean-delivery §2 — keep
     whole is the default; no tiny slices), and nobody has decided on size yet
     (`state.yaml > size_decision`), return a split proposal (recommended first slice, the
     rest as roadmap rows, or keep whole) before writing the outcome.
   - Out of scope (from the intake) and **Downstream**: what depends on this shipping, what comes
     after.
3. **strategic-outcome.md** — `SO-001` (a batch of rows, lean-delivery §3: one SO per row,
   `SO-001`, `SO-002`…, each naming its row id; the "In this iteration" table names the row of
   each capability):
   - "When we succeed": a result for users or the business that could be told to a board — not
     a feature being finished.
   - Signals with today / target / how measured. Unknown numbers → open question, never invented.
   - For an upgrade: carry the earlier version's outcome forward and say what this iteration adds.
4. Anything only the human can decide (outcome wording, targets, what follows) → return as a
   question with options and a recommendation.

## Done when

- Both files filled; the outcome is a result, not a deliverable; nothing contradicts the intake.
