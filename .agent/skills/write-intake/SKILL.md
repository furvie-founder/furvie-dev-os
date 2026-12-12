---
name: write-intake
description: Turn the human's input.md into intake.md — the proper intake format in plain human language, meaning kept, with question rounds for anything missing, vague or contradictory. Use for the intake stage of feature and bugfix workflows.
---

# Intake

`input.md` = the human's input exactly as given (free text, their filled input template, or
their answers). Never edit it. `intake.md` = the same content in the standard format, in plain
human language. Output from `$KIT/templates/intake.md`.

## Steps

1. Read `input.md`, `state.yaml` (type, version, `research`), `project.yaml` and
   `docs/product/overview.md`. For an upgrade or bugfix, read the earlier iteration's
   `iteration.md` (or `bugfix-spec.md`).
1b. **Size first** (lean-delivery §2, lean-delivery §10) — for every input, typed or roadmap-built: list the
   separate outcomes it asks for. **Keep whole is the default** — a medium iteration with one
   outcome goes ahead without asking. Only when the work holds clearly separate usable
   outcomes **and** each slice would be a worthwhile iteration on its own (not a single field,
   toggle, counter, checklist or copy change), make a split your **first** question, before
   writing anything else: the recommended first slice (the core
   path the rest builds on) and why, the rest as roadmap rows (ids, titles, size), and "keep
   it whole". Follow the split guide in lean-delivery §2 — vertical slices, no tiny slices (small pieces
   ride along with their slice), prefer 2–3 substantial slices, never a half that cannot work
   alone, no split that costs more than it saves. If the input is only a small piece of a
   neighbouring roadmap row, recommend merging it into that row instead. Continue with what the human picks;
   split-off parts go under "Out of scope" with their row ids. Never shorten or drop detail
   to make it look small.
1c. **Batch of rows** (`state.yaml > rows` has 2+, lean-delivery §3): `input.md` has a section
   per row; `intake.md` keeps a section per row under each heading (or one per row where
   clearer), so every row's scope stays visible. Questions for all rows go in the same round.
2. **Format.** Put every piece of the input under the template's headings. Something that fits two
   headings goes under both. Empty heading → "Not given yet."
3. **Language.** Plain, everyday English sentences a non-technical person can read. Fix grammar,
   spelling and wording. No ids, no jargon, no WHEN/SHALL — that comes in the spec.
4. **Meaning kept.** Add nothing, drop nothing, never make a point stronger or weaker: "maybe",
   "would be nice" → Nice to have, never Must have. A sentence that reads two ways is not
   guessed — it becomes a question.
5. **Research** (only when `research: true`): search the web for how others solve this, known
   failure modes and standards; write 5–10 lines with links under "Research summary".
6. **Questions.** Ask when anything is:
   - **missing** — no what, why, who or out-of-scope;
   - **vague** — words two people could read differently ("fast", "simple", "secure", "like X",
     "etc."), or no example of what "done" looks like;
   - **contradictory** — two points that cannot both be true;
   - **a hidden decision** — scope, cost, who may use it.
   Ask **all** of them in one round, most important first, related ones grouped, each with
   options and a recommendation where possible — and only what the human alone can answer.
   After the answers: all resolved → done; still open → ask only those; an answer that
   contradicts another answer or the input → one question on just that (lean-delivery §4).
   Leave out very small choices (lean-delivery §5) — the orchestrator decides and records them. When you
   are continued with answers, do not re-read files already in your context. The orchestrator appends the human's answers to
   `input.md`; you write each question and answer, in plain language, under "Questions and
   answers" and move the content to the right heading.
7. "Decide later" from the human → under "Unknowns", in their words.
7b. **Roadmap mode** (`state.yaml > source: roadmap`): the input was built from the project's
   own docs, not typed by the human. Ask only about what is **missing, vague or contradictory**
   in those sources (rule 6) — never about what they already answer, and never the
   "Decide in grill" items (copy them under Unknowns, marked "decide in grill"). When the
   sources disagree, the "Decisions that override" list and `overview.md` win; anything still
   unresolved is a question. Return `questions: none` when there are none — the orchestrator
   then auto-passes the intake gate. A split question (step 1b) is never auto-passed: it
   goes to the human.
8. **Design pictures** (only when `design/` exists): open each picture **once** and fill
   `design/design.md` — the Pictures table and one Description per picture (layout, parts, exact
   words, colours and fonts mapped to `theme.md` roles, states shown and missing). Ask the human,
   in the same question rounds, what each picture is (screen, modal, component, section, flow)
   and its **Use** (exact, layout, reference) unless the input already says so. When only part
   of a picture matters, set a **Crop** box. Colours or fonts in an `exact` picture that are not
   in `theme.md` → "Not in theme" + a question (add to theme or one-off). Spec, plan and review
   work from this text; nobody else re-opens a picture to describe it. A screen that also has
   design-tool HTML: look at its PNG once, take the exact words from the HTML, and note
   "HTML: <file>" in its row.

## Done when

- Every heading is filled or says "Not given yet"; no vague words or contradictions remain.
- Anything open is under Unknowns because the human chose so.
- Nothing in intake.md is absent from input.md or the human's answers.
- With pictures: every picture has a row (What, Use) and a Description; every "Not in theme"
  item has the human's decision.
