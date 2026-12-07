# Next.js guidelines

Generic standards for any Next.js (App Router) app, on top of `typescript-guidelines.md`,
`react-guidelines.md`, `tailwind-guidelines.md` and `ui-guidelines.md`. Loaded for every task
that touches a Next.js app (`project.yaml > apps`, `kind: nextjs`). One line per rule; steps
live in skills (`nextjs-setup-app`, `nextjs-add-page`, `nextjs-add-form`).

Project-specific values come from `project.yaml`: app paths and domains (`apps`), the API app,
the shared types package (`conventions.types_package`).

## 1. Version and docs — look before you write
1. Next.js changes quickly. Before using any Next.js API, read the version-matched docs bundled
   in the app (`node_modules/next/dist/docs/`, and the `AGENTS.md` that `next dev` generates on
   16.3+). Never rely on memory for caching, routing or config options.
2. Use the latest stable Next.js when an app is created; keep every app in the monorepo on the
   same version.

## 2. App layout (inside the app's `src/`)
```
app/                    routes only: page.tsx, layout.tsx, loading.tsx, error.tsx, not-found.tsx
  (group)/              route groups to share layouts, e.g. (auth), (dashboard)
components/             components used by this app only (shared ones live in the ui package)
lib/                    api client, auth helpers, formatting
lib/api/                one typed function per API call, using the shared types package
config/                 env schema (Zod) — server and public variables separated
```
1. `app/` holds routing files only; logic and components live outside it.
2. Shared, reusable UI lives in the project's ui package, not copied between apps.

## 3. Server and client components
1. Every component is a server component unless it needs state, effects, event handlers or
   browser APIs — only then `'use client'`, placed as low in the tree as possible.
2. Pages fetch their data on the server (server components), not with `useEffect`.
3. Client components receive plain, minimal props (`react-guidelines.md` §5).
4. No module-level mutable state in server code — it is shared between requests and users.
5. Deduplicate the same fetch within one request with `React.cache()`.

## 4. Talking to the API
1. The browser and the Next.js server call the backend API only through `lib/api/` functions;
   no `fetch` scattered in components.
2. Request and response types come from the shared types package (Zod schemas), never
   re-declared.
3. Server-side calls forward the user's session cookie to the API; the API decides who the
   user is — Next.js never trusts its own guess.
4. Mutations use Server Actions that call `lib/api/`. Every Server Action checks the session
   like an API route and validates its input with the shared schema.
5. API error codes are mapped to user messages in one place; never show raw error text.
6. Every API call has a timeout and a handled failure state.

## 5. Caching and freshness
1. Decide caching per route on purpose (static, revalidated, or dynamic) and write the reason
   in the page file's top comment; per-user pages are never cached across users.
2. After a mutation, revalidate exactly the paths or tags it changed.
3. Public pages (e.g. a shareable profile) are cached and revalidated when their data changes.

## 6. Routes and states
1. Every route that loads data has `loading.tsx` (or a `<Suspense>` fallback) and `error.tsx`.
2. Missing or not-yours records call `notFound()` — the same 404 for both.
3. Auth-only route groups check the session in their layout and redirect to sign-in when
   missing; the API still enforces access.
4. Links use `<Link>`; programmatic navigation only after an action completes.

## 7. Metadata and SEO
1. Every page sets its title and description (`metadata` / `generateMetadata`).
2. Public pages add Open Graph image, title and description, and a canonical URL; private
   pages are `noindex`.
3. One `<h1>` per page.

## 8. Images, fonts and assets
1. Images use `next/image` with width and height (or `fill` with a sized parent); above-the-fold
   images get `priority`, the rest load lazily.
2. Fonts load through `next/font` and are exposed as CSS variables used by the theme
   (`tailwind-guidelines.md` §1).
3. Remote image hosts are listed explicitly in the Next.js config — no wildcards.

## 9. Environment
1. Env variables are validated at build/start with Zod; server-only and public
   (`NEXT_PUBLIC_*`) variables are separate schemas.
2. Secrets are never `NEXT_PUBLIC_*` and never imported into client components
   (`server-only` package on modules that must stay on the server).

## 10. Security
1. Security headers are set in the Next.js config (CSP, frame options, referrer policy).
2. User-generated content is rendered as text; `dangerouslySetInnerHTML` only with sanitised
   HTML and a comment saying why.
