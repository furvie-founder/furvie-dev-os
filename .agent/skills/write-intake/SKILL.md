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
1b. **Scope first** (constitution §8.4, §8.9) — for every input, typed or roadmap-built: list
   the separate things it asks for (outcomes, capabilities). Over the scope limits for the
   track (`lite` 1 outcome · 2 capabilities; `full` 1 outcome · 4 capabilities) → write
   nothing else yet. Return as your **first** question a split proposal: the
   first slice for this iteration (recommended, with why), the rest as new roadmap rows (ids,
   titles, size), and "keep it whole" as an option. Continue only with the slice the human
   picks — the other parts go under "Out of scope" with their new row ids. Never shorten or
   drop detail inside the slice to make it look small.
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
   Ask **all** of them in one round (up to 8), most important first, with options and a
   recommendation where possible. A second round only for follow-ups the answers raised; after
   that, anything open goes under "Unknowns" as "decide in grill" (constitution §8.5). When you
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
   then auto-passes the intake gate. A row over the scope limits is never auto-passed: the
   split question (step 1b) goes to the human.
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
