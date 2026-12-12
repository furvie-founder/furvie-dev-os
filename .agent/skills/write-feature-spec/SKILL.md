---
name: write-feature-spec
description: Write the iteration's spec files from an approved intake and iteration doc — capabilities.md (C-001…), intent-specs.md (IS-001… with acceptance criteria, invariants and an agent hand-off) and risks.md (R-001… with yes/no gate criteria), all traced to the strategic outcome. Use for the spec stage of the feature workflow.
---

# Feature spec (capabilities, intent specs, risk gates)

Outputs from `$KIT/templates/`: `capabilities.md`, `intent-specs.md`, `risks.md`. Ids restart in
every iteration (constitution §14).

**Detail** (lean-delivery §2): no limit on length, ACs or capabilities — write every AC, case
and detail the work needs. Many ACs alone are no reason to split. Only if writing the spec
shows clearly separate usable outcomes, each worth an iteration on its own (lean-delivery §2), and size is
not decided yet, return a split proposal with your recommendation. Write
for a builder: no restating the intake, "none" for a section with nothing to say, each
decision written once where it applies. Long detail only some tasks need may go in
`details/<topic>.md`, linked from the IS, so briefs carry only what each builder needs.

## Steps

1. Read `intake.md`, `iteration.md`, `strategic-outcome.md`, `project.yaml`, project rules, and the
   `docs/architecture/` files the iteration touches.
2. **Capabilities** — `C-001…`, one per thing the system must be able to do. What, not how; no
   technology. Each: Supports `SO-001`, Who, Description, its Intent spec. In a batch of rows
   (lean-delivery §3) each also names its **Row** (version id) and supports that row's SO.
3. **Intent specs** — one `IS-nnn` per capability, all twelve sections:
   - **Acceptance criteria** `AC-01…` numbered across the whole file (never restart per IS), in the
     form `WHEN <situation> THE SYSTEM SHALL <observable result>`, each with how it is checked.
     Cover only the cases that apply (happy path, invalid input, empty state, not found,
     unauthorised, duplicate, limits, third-party failure); one AC may cover several error
     cases of one behaviour.
   - **Invariants** must be checkable by code or a test. Vague → rewrite or ask.
   - **Hand-off to agents** (section 12) is the most important section: precise, complete, no
     ambiguity — a builder reads only the ACs and this section (it is copied into its brief).
     Keep it under ~25 lines.
   - Personal data: every field named with its purpose.
   - UI: list the states. With `design/design.md`, link each picture to its ACs (fill its **For**
     column) from the Descriptions — do not re-open pictures. A state with no picture → an open
     question. Behaviour in the IS wins over a picture.
4. **Risk gates** — `R-001…`, usually 2–4. Risks that could sink the iteration first. Each names
   the SO and Cs it threatens, impact, likelihood, mitigation, and **gate criteria that are yes/no
   checkable**. An open architecture or product decision → its own gate of type "decision
   required".
5. Fill the "In this iteration" table in `iteration.md` with the real C / IS / R ids.
6. Traceability: every IS → C → SO; every R → SO + C. Fix breaks before returning.
7. Open questions stay in each IS's section 11 and are returned as questions — an IS with open
   questions stays `Status: Draft`.

## Versioning

- First complete draft is `v1` for all spec files together. Grill answers produce `v2`, `v3`…
- After the grill-spec gate the orchestrator sets `Status: LOCKED`. Later changes go only under
  `## Changes after approval` in the file that changes.

## Done when

- Every capability has one IS; every AC has an id, an IS and a check; every R has yes/no criteria.
- Traceability is complete and `iteration.md` lists every C, IS and R.
