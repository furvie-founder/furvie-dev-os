# Tailwind guidelines

Generic standards for styling with Tailwind CSS v4, on top of `typescript-guidelines.md`.
Loaded for every task that touches UI. One line per rule; steps live in skills. Works with
shadcn/ui (`shadcn` skill): its CSS variables are the theme tokens.

Each project's look is decided once per project — by `setup-project` (from the brand MCP, Figma,
reference images, or a proposal), written to `docs/product/theme.md` and approved by the human —
and applied as tokens by `nextjs-setup-app`. Screens come from the iteration's Figma or reference
images, or the `frontend-design` skill when neither is given. Builders use the tokens; they never
invent a look.

## 1. Tokens — the only source of the look
1. All colours, fonts, font sizes, radii, shadows and motion durations are theme tokens, defined
   once in the ui package's global CSS (`@theme` / shadcn CSS variables). Every app imports it.
2. Colours are **semantic** (`bg-primary`, `text-muted-foreground`, `border-destructive`), never
   raw palette classes (`bg-blue-500`) or hex values.
3. No arbitrary values in classes (`w-[317px]`, `text-[#ff6600]`, `mt-[13px]`). If a value is
   needed, it becomes a token first — through the design, not ad hoc.
4. A new token is added only when `theme.md` (changed and approved) or a locked spec asks for it.
5. Dark mode, if designed, comes from the tokens (`.dark` variables) — no manual `dark:` colour
   overrides in components.

## 2. Writing classes
1. Mobile-first: base classes for phones, `sm:` / `md:` / `lg:` add for larger screens.
2. Layout with flex/grid and `gap-*`; no `space-x-*` / `space-y-*`.
3. `size-*` when width and height are equal; `truncate` / `line-clamp-*` for long text.
4. Conditional classes go through the one `cn()` helper (clsx + tailwind-merge) from the ui
   package — no template-string ternaries.
5. Component variants are defined in one place per component (`cva`), not repeated at call
   sites.
6. `className` on a shared component is for layout (margin, width, grid placement), never to
   change its colours or typography.
7. No `@apply` except in the base layer of the global CSS.
8. No inline `style` for anything a class or token can express.
9. Class order is fixed by the Prettier Tailwind plugin — never hand-sorted.

## 3. Motion
1. Animate `transform` and `opacity` only; list transition properties — never `transition-all`.
2. Durations and easings come from tokens.
3. Every animation has a `motion-reduce:` variant (reduced or none).

## 4. Shared components
1. Use an existing ui-package or shadcn/ui component before writing styled markup.
2. shadcn's files (the ui package's `shadcn/` folder) are never edited, so they can be updated
   safely. To change a component's look or behaviour, wrap it in **our** component in the ui
   package (`components/`, with our `cva` variants) — once, for everyone (`shadcn-add-component`).
3. Most look changes need no component change at all: change the theme token instead (update
   `theme.md`, get it approved, re-apply it to the ui package).
4. Apps import components only from the ui package's public entry — never from `shadcn/`, deep
   paths, or copies inside an app.
5. New shared components follow the ui package's patterns (variants, `cn()`, tokens, states).
