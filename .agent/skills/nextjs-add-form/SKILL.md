---
name: nextjs-add-form
description: "Add one form to a Next.js app — shared Zod schema from the types package, shadcn/ui Field components, client-side checks plus a Server Action that re-validates and calls the API, field errors from API error codes, pending/success states, accessible and mobile-friendly, with tests. Use when a task adds a form such as add pet, edit profile or sign-in."
---

# Next.js — add a form

Follows `typescript-guidelines.md`, `react-guidelines.md`, `nextjs-guidelines.md`,
`tailwind-guidelines.md` and `ui-guidelines.md` (§3 forms). Uses the `shadcn` skill (its form
rules: `FieldGroup`, `Field`, `data-invalid` / `aria-invalid`). Steps only.

## Inputs
- The task, its `proves` ACs, the spec's fields (label, type, required, limits, help text) and
  copy, and the API endpoint the form submits to with its designed error codes.
- The form's design: the task's `design` pictures (rules below); no pictures → design the screen with `$KIT/skills/frontend-design/SKILL.md` inside the project theme.
- **Design pictures** (the task's `design` list, opened once): follow each picture's **Use** in
  `design/design.md` — `exact`: match layout, spacing, sizes and words as closely as you can
  (with design-tool HTML: take words, spacing and sizes from it, mapped to theme tokens);
  `layout`: same structure and order, details from the theme; `reference`: the idea only,
  designed inside the theme (`$KIT/skills/frontend-design/SKILL.md`). Always theme tokens and
  ui-package components; a value in "Not in theme" follows the human's decision there. A
  colour or font not in the theme and not decided → stop and ask.
- The request schema in the shared types package (the same one the API validates with).

## Steps
1. **Check** — the endpoint and schema exist (or are built in an earlier task); every field and
   error is in the spec / tech design. Missing → spec gap, stop. Read one existing form.
2. **Schema** — import the request schema from the shared types package; never re-declare
   fields or limits in the app.
3. **Server Action** — in the route's `actions.ts` (`'use server'`):
   - check the session first (`requireSession()`), like an API route;
   - validate the input with the same schema;
   - call the `lib/api/` function; map API error codes to field errors or a form error
     (`lib/api/errors.ts`);
   - on success, revalidate exactly the paths/tags that changed and redirect or return success.
4. **Form component** (`'use client'`) — shadcn/ui `FieldGroup` + `Field` with a visible label
   for every input; correct `type`, `inputMode`, `name`, `autoComplete`; limits from the schema
   shown where helpful; client-side validation with the same schema for instant feedback.
5. **Submit** — `useActionState` (or the version's documented equivalent) for pending and
   result: the button stays enabled until the request starts, then shows a pending label
   ("Saving…") and ignores repeat clicks.
6. **Errors** — each error next to its field (`data-invalid` on `Field`, `aria-invalid` on the
   control), saying how to fix it; a form-level error for the rest; focus moves to the first
   error; errors announced (`aria-live`).
7. **Success** — confirm with the action's own word ("Pet added"), then the designed next step.
8. **Leaving** — warn on unsaved changes when the form is long or edits existing data.
9. **Tests** — component tests: required fields, each limit, server error codes mapped to the
   right field, pending state, success; Server Action test: rejects without a session and with
   invalid input. End-to-end test when the form completes an AC journey.
10. **Look at it** — fill it by keyboard only, on 390 px and 1280 px; paste into fields; submit
    with errors.
11. **Run** typecheck, lint and tests.

## Done when
- Valid input saves through the API, every designed error shows next to the right field with a
  fix, the form works by keyboard and on phone, and checks pass.

## Never
- Trust client-side validation alone — the Server Action and the API validate again.
- Re-declare a schema, a limit or an error message the shared types package or the API already
  defines.
- Block paste, disable zoom, or use placeholder text instead of a label.
- Show raw API error text to the user.
