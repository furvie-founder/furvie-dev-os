---
name: nextjs-setup-app
description: "Create a Next.js (App Router) app once inside the pnpm monorepo — Tailwind v4 and the shared ui package (shadcn/ui) themed from the approved theme.md, env schema, typed API client on the shared types package, session forwarding, error/loading/not-found pages, security headers, Vitest + Testing Library and Playwright. Use once per Next.js app (e.g. dashboard, showcase), after turborepo-setup; never on an existing app."
---

# Next.js — set up an app

Follows `typescript-guidelines.md`, `react-guidelines.md`, `nextjs-guidelines.md`,
`tailwind-guidelines.md` and `ui-guidelines.md`. Uses the `shadcn` skill for components and
theme. Steps only.

## Inputs
- `project.yaml > apps` — this app's name, path and domain (`kind: nextjs`), the API app and its
  domain, and the ui package path.
- `conventions.types_package` — request/response schemas.
- Latest stable Next.js (`pnpm view next version`) and the create-next-app flags of that
  version (`pnpm dlx create-next-app@latest --help`) — never from memory.

## Steps
1. **Check** — the app folder does not exist (or is empty); the monorepo exists
   (`pnpm-workspace.yaml`, shared config and types packages). Read the root `package.json`,
   `.nvmrc` and the shared tsconfig and ESLint config.
2. **Create the app** with create-next-app through pnpm at the app path: TypeScript, App
   Router, `src/` directory, Tailwind, ESLint, import alias `@/*`, no git init. Then make it
   extend the shared tsconfig and ESLint config; set the dev port from config; remove sample
   content and sample assets.
3. **Layout** — create the folders in `nextjs-guidelines.md` §2 (`app/`, `components/`, `lib/`,
   `lib/api/`, `config/`).
4. **UI package and theme** — with the `shadcn` skill (pnpm runner), set up shadcn/ui for the
   monorepo so components and the global CSS live in the ui package and this app imports them.
   Layout as in `shadcn-add-component`: shadcn's `ui` alias points at `src/shadcn/` (never
   edited), our components in `src/components/`, one `cn()` in `src/lib/`, one public entry
   `src/index.ts`. If the ui package already has them (a second app), only connect this app to it.
   **Apply the approved `docs/product/theme.md`** (first app only): map its colour roles onto
   shadcn's CSS variables in the ui package's global CSS (`@theme inline` for tokens without a
   shadcn slot), pin the radius steps, shadows, motion and type-scale tokens, and build our
   wrapper variants for its recipes (`shadcn-add-component`) — following
   `$KIT/skills/shadcn/design-system.md` Steps 3–5 except that shadcn files are never edited.
   No approved theme.md → stop: run `/run setup` first.
5. **Fonts** — load theme.md's fonts with `next/font` as the CSS variables the theme uses.
6. **Env** — `config/env.ts` with two Zod schemas (server-only and `NEXT_PUBLIC_*`): at least the
   API base URL and this app's public URL; the app fails to build/start when a value is
   missing. Add each variable to `.env.example`.
7. **API client** — `lib/api/client.ts`: one fetch wrapper with the base URL from config, a
   timeout, JSON parsing, the API's standard error format turned into a typed error with its
   `code`, and — on the server — forwarding of the incoming session cookie. Error codes map to
   user messages in one file (`lib/api/errors.ts`).
8. **Session helper** — `lib/auth.ts` with a server-only `getSession()` that asks the API who the
   user is (never decodes tokens itself) and a `requireSession()` that redirects to sign-in.
   Skip if this app has no logged-in area.
9. **App-wide states** — root `layout.tsx` (lang, fonts, metadata defaults, skip link),
   `not-found.tsx`, `error.tsx`, `global-error.tsx`, `loading.tsx` — using shared components and
   tokens, with plain copy (`ui-guidelines.md` §7).
10. **Config** — security headers (CSP, frame options, referrer policy), allowed remote image
    hosts listed exactly, `poweredByHeader: false`.
11. **Tests** — Vitest + Testing Library for components (jsdom) with one example test of the
    not-found page; Playwright config pointing at this app's dev URL, at phone and desktop
    viewports, with one smoke test that the home page loads.
12. **Scripts** — the app's `dev`, `build`, `start`, `lint`, `typecheck`, `test`, `test:e2e`
    scripts work through the root turbo scripts.
13. **Run** `pnpm install`, then from the root `pnpm lint`, `pnpm typecheck`, `pnpm test`,
    `pnpm build`; start the app and open it at phone and desktop widths; stop it by its PID.

## Done when
- The app builds and starts, shows the not-found and error pages with shared components and
  tokens, refuses to start with a missing env variable, and every root check passes.

## Never
- Colours, fonts or sizes that are not in the approved `theme.md`.
- `fetch` to the API outside `lib/api/`; tokens decoded in Next.js; secrets in
  `NEXT_PUBLIC_*`.
- npm or npx in this repo — pnpm only.
- Leave create-next-app sample code or assets.
