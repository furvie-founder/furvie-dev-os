# React guidelines

Generic standards for React components in any app, on top of `typescript-guidelines.md`. Loaded
for every task that touches React code. One line per rule; steps live in skills. Selected from
Vercel's `react-best-practices` and `composition-patterns`, adapted to this kit.

## 1. Components
1. One component per file, named export, PascalCase file content, kebab-case file name
   (`pet-card.tsx` exports `PetCard`).
2. Never define a component inside another component — it remounts on every render.
3. Small and single-purpose: a component that needs more than ~5 props or several boolean modes
   is split.
4. No boolean props that switch behaviour (`isCompact`, `isEditable`): use composition (children,
   compound components such as `Card` / `CardHeader`) or explicit variant components
   (`PetCardCompact`).
5. Prefer `children` over `renderX` props.
6. React 19+: no `forwardRef` (pass `ref` as a prop); `use()` instead of `useContext()`.
7. Conditional rendering uses a ternary or an early return, not `&&` with numbers or strings
   (`count && …` renders `0`).

## 2. State
1. Derive values during render; never copy props or other state into state, and never sync
   them with an effect.
2. Keep state as low as possible; lift it only to the nearest common parent. Shared state for a
   section lives in one provider, which is the only place that knows how it is stored.
3. Use functional updates when the new state depends on the old (`setCount((c) => c + 1)`).
4. Expensive initial values use lazy init (`useState(() => build())`).
5. Values that change often but don't affect rendering (timers, last scroll position) go in a
   `useRef`, not state.
6. UI state that someone may want to share or reload (filters, tabs, pagination, open panel)
   lives in the URL query, not only in `useState`.

## 3. Effects
1. An effect is for syncing with something outside React (a subscription, the DOM, a timer) —
   not for reacting to user actions. Interaction logic goes in the event handler.
2. Effect dependencies are complete and primitive where possible; split an effect that does two
   independent things.
3. Every subscription or timer an effect starts is cleaned up.
4. No data fetching in effects in server-rendered apps — fetch on the server
   (`nextjs-guidelines.md` §3).

## 4. Performance
1. Independent async work runs in parallel (`Promise.all`); await only where the value is
   needed — no request waterfalls.
2. Stream slow parts with `<Suspense>` boundaries instead of blocking the whole page.
3. Heavy, rarely used components load lazily (`next/dynamic` / `React.lazy`).
4. Import from a package's specific entry, not a huge barrel, when the package offers one.
5. Analytics and other third-party scripts load after the page is interactive.
6. Memoise only measured hot spots (`memo`, `useMemo`, `useCallback`); never for simple values.
7. Keep typing responsive: `startTransition` / `useDeferredValue` for expensive updates
   triggered by input.
8. Lists of more than ~50 items are paginated or virtualised.
9. No layout reads (`getBoundingClientRect`, `offsetHeight`) during render.

## 5. Data on the client
1. Pass the smallest data a client component needs — not whole API responses.
2. Never put secrets, tokens or private fields in props of client components; everything passed
   to a client component is visible in the browser.
3. `localStorage` data is versioned and minimal; never store tokens or personal data there.

## 6. Hydration
1. Server and client render the same output: dates, random values and browser-only data are
   rendered on the client or formatted the same on both sides.
2. `suppressHydrationWarning` only where a mismatch is expected and harmless (e.g. a timestamp).

## 7. Tests
1. Component tests (Vitest + Testing Library) query by role and label, the way a user finds
   things — never by CSS class.
2. Test behaviour (what the user sees and can do), not implementation (state, hooks).
