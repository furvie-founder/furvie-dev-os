---
name: shadcn-add-component
description: "Add a shared UI component to the ui package the shadcn way, without editing shadcn's files — use a shadcn component as is, wrap it with our variants, or compose a new product component (e.g. pet card) from shadcn parts and theme tokens — with every state, accessibility and tests, exported through the ui package's one public entry. Use when a task needs a component in more than one place, or a design recipe needs a Furvie-specific variant."
---

# shadcn — add a shared component

Follows `typescript-guidelines.md`, `react-guidelines.md`, `tailwind-guidelines.md` and
`ui-guidelines.md`. Uses the `shadcn` skill (CLI, docs, component rules) with
`pnpm dlx shadcn@latest`. Tests with `vitest-write-component`. Steps only.

## How the ui package is laid out
```
packages/ui/src/
  shadcn/        shadcn's files, added by its CLI — never edited (safe to update)
  components/    OUR components: wrappers with our variants, and product components
  lib/cn.ts      the one cn() helper
  styles/        global CSS with the theme tokens (from docs/product/theme.md)
  index.ts       the one public entry — apps import only from here
```
shadcn's `components.json` points its `ui` alias at `src/shadcn/`, so `add` never writes into
our folder.

## Inputs
- The task, its ACs, and the component in the spec or theme.md (purpose, variants, states,
  content limits, behaviour), plus the task's `design` pictures.
- **Design pictures** (the task's `design` list, opened once): follow each picture's **Use** in
  `design/design.md` — `exact`: match layout, spacing, sizes and words as closely as you can
  (with design-tool HTML: take words, spacing and sizes from it, mapped to theme tokens);
  `layout`: same structure and order, details from the theme; `reference`: the idea only,
  designed inside the theme (`$KIT/skills/frontend-design/SKILL.md`). Always theme tokens and
  ui-package components; a value in "Not in theme" follows the human's decision there. A
  colour or font not in the theme and not decided → stop and ask.
- The ui package's shadcn config (`pnpm dlx shadcn@latest info --json`) and installed
  components.

## Steps
1. **Check** — it does not already exist in `components/` or `shadcn/`; search shadcn
   (`pnpm dlx shadcn@latest search`, `docs <name>`) before building anything. Read one existing
   wrapper for the pattern.
2. **Pick the kind**
   - **As is** — shadcn's component fits: `pnpm dlx shadcn@latest add <name>` (into `shadcn/`),
     then re-export it unchanged from `index.ts`.
   - **Wrapper** — it needs our variants, sizes or defaults: add the shadcn component, then
     `components/<name>.tsx` renders it with our `cva` variants merged through `cn()`; same
     props plus ours; same name for apps (`Button`).
   - **Product component** — something shadcn doesn't have (pet card, QR badge, photo
     uploader): compose it in `components/` from shadcn parts and tokens only.
3. **Variants** — explicit variants for real design recipes, not boolean switches
   (`react-guidelines.md` §1.4); names from theme.md's recipes or the design pictures.
4. **States** — default, hover, focus-visible, active, disabled, loading, error/invalid, empty,
   long and short content (`ui-guidelines.md` §4); each is visible and token-based.
5. **Accessibility** — semantic element, accessible name, keyboard behaviour, focus ring, ARIA
   only where HTML can't express it; follow the shadcn component rules (titles on dialogs,
   items inside groups, `data-invalid` / `aria-invalid`).
6. **Export** — add it to `index.ts` (named export). Apps never import from `shadcn/` or deep
   paths.
7. **Show it** — add it to the design system page (variants × states) if that page exists.
8. **Tests** — with `vitest-write-component`: each variant renders, states, keyboard behaviour,
   accessible name; for product components, the behaviour the spec describes.
9. **Run** typecheck, lint, tests from the root; look at it at 390 px and 1280 px.

## Done when
- The component is exported from the ui package's public entry, uses only tokens and shadcn
  parts, handles every state, works by keyboard, and its tests pass.

## Never
- Edit a file in `shadcn/` — change behaviour or look in a wrapper instead.
- Raw colours, arbitrary values, or a variant neither theme.md nor the spec defines.
- Import shadcn files directly from an app, or build a component inside an app that two apps
  need.
- Copy a component into an app to change it.
