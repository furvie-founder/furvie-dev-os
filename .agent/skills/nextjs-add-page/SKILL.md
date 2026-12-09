---
name: nextjs-add-page
description: "Add one page (route) to a Next.js app — server component that loads its data through lib/api, loading/error/not-found states, auth check for private routes, caching decision, metadata/SEO, built from shared components and theme tokens, with tests. Use when a task adds or rebuilds a screen such as /pets or /p/[code]."
---

# Next.js — add a page

Follows `typescript-guidelines.md`, `react-guidelines.md`, `nextjs-guidelines.md`,
`tailwind-guidelines.md` and `ui-guidelines.md`. Uses the `shadcn` skill for components.
Steps only.

## Inputs
- The task, its `proves` ACs, and the spec's screen description (what the user sees and can do,
  states, copy) — plus the task's `design` pictures (rules below); no pictures → design the screen with `$KIT/skills/frontend-design/SKILL.md` inside the project theme.
- **Design pictures** (the task's `design` list, opened once): follow each picture's **Use** in
  `design/design.md` — `exact`: match layout, spacing, sizes and words as closely as you can
  (with design-tool HTML: take words, spacing and sizes from it, mapped to theme tokens);
  `layout`: same structure and order, details from the theme; `reference`: the idea only,
  designed inside the theme (`$KIT/skills/frontend-design/SKILL.md`). Always theme tokens and
  ui-package components; a value in "Not in theme" follows the human's decision there. A
  colour or font not in the theme and not decided → stop and ask.
- The API endpoints the page uses (tech design / OpenAPI) and their schemas in the shared types
  package.

## Steps
1. **Check** — read the app's routes, `lib/api/`, and one similar page. Confirm the route, data
   and every state are in the spec; anything missing → spec gap, stop.
2. **API functions** — add or reuse the `lib/api/` functions the page needs, typed from the
   shared schemas. Never call `fetch` in the page.
3. **Route** — `app/<route>/page.tsx` as a server component:
   - private route → the session check is in its route group's layout (add the group if
     missing);
   - load data on the server, independent calls in parallel (`Promise.all`);
   - missing or not-yours record → `notFound()`.
4. **Caching** — choose static, revalidated or dynamic for this route; write the reason in a
   top comment. Per-user pages are dynamic; public pages are cached and revalidated when their
   data changes.
5. **States** — `loading.tsx` (skeleton in the shape of the content), `error.tsx` (what happened,
   retry), the empty state (what this place is for, the next action) — per `ui-guidelines.md`
   §4.
6. **UI** — compose from shadcn/ui and ui-package components first; app-only components in
   `components/`; `'use client'` only for the interactive parts, as low as possible. Theme
   tokens only — no raw colours or arbitrary values. Mobile-first.
7. **Copy** — the exact words from the spec; where the spec has none, plain user-facing words
   (`ui-guidelines.md` §7) and note them in the report for review.
8. **Metadata** — title and description; public pages add Open Graph and canonical URL;
   private pages `noindex`.
9. **Tests** — component tests for interactive parts (Testing Library, by role and label); an
   end-to-end test when the page completes an AC journey (`playwright-write-e2e`).
10. **Look at it** — run the app; check the page at 390 px and 1280 px with real-looking data,
    empty data and long text; keyboard through it.
11. **Run** typecheck, lint and tests.

## Done when
- The page shows the designed data and every state (loading, empty, error, not found), works by
  keyboard and on phone and desktop, uses only tokens and shared components, and checks pass.

## Never
- Fetch data in `useEffect` for what the server can load.
- Show another user's data, or a different message for "not found" vs "not yours".
- Raw colours, arbitrary values, or a visual style that is not in `theme.md`.
- Add a route that is not in the locked spec.
