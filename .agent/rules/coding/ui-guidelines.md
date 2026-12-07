# UI guidelines — usable, accessible, clear

Generic standards for every screen, on top of `react-guidelines.md` and
`tailwind-guidelines.md`. Loaded for every task that touches UI; qa reviews UI against every
numbered rule. Based on Vercel's Web Interface Guidelines and the writing guidance in
Anthropic's `frontend-design`, adapted to this kit.

## 1. Accessibility
1. Use semantic HTML before ARIA: `<button>` for actions, `<a>`/`<Link>` for navigation — never
   a `<div>` or `<span>` with a click handler.
2. Icon-only buttons have `aria-label`; decorative icons have `aria-hidden="true"`.
3. Every form control has a visible `<label>` (or `aria-label` when a visible one is impossible).
4. Images have `alt` (`alt=""` when decorative).
5. Headings are in order (`h1` → `h2` → `h3`); one `h1` per page; a skip link to main content.
6. Async updates (toasts, inline validation) are announced (`aria-live="polite"`).
7. Colour contrast meets WCAG AA; colour is never the only way information is shown.
8. Dialogs, sheets and drawers have a title (visually hidden if needed).

## 2. Keyboard and focus
1. Everything clickable works with the keyboard, in a logical tab order.
2. Visible focus on every interactive element (`focus-visible:` styles); never remove an outline
   without a replacement.
3. Sticky headers or overlays never cover the focused element.
4. `autoFocus` only for the single main input on desktop.

## 3. Forms
1. Correct `type`, `inputMode`, `name` and `autoComplete` on every input; spellcheck off for
   emails and codes.
2. Never block paste.
3. The submit button stays enabled until the request starts, then shows a pending state; a
   second click does nothing.
4. Errors appear next to their field, say how to fix it, and focus moves to the first error on
   submit.
5. Unsaved changes warn before leaving the page.
6. Destructive actions ask for confirmation or offer undo — never immediate.

## 4. States every screen handles
1. Loading — skeletons in the shape of the content, text ending in `…` ("Saving…").
2. Empty — says what this place is for and offers the next action.
3. Error — says what happened and what to do; offers retry where it makes sense.
4. Long and short content — names, notes and lists from users can be 1 character or 500:
   `truncate` / `line-clamp-*` / `break-words`; flex children get `min-w-0`.
5. Success — confirms with the same word as the action ("Publish" → "Published").

## 5. Responsive and touch
1. Works from 360 px wide phones up; no horizontal scroll; touch targets at least 44 × 44 px.
2. Never disable zoom (`user-scalable=no`, `maximum-scale=1`).
3. Full-bleed layouts respect safe areas (`env(safe-area-inset-*)`).
4. Modals and drawers use `overscroll-behavior: contain`.
5. Gestures always have a tap/click and keyboard alternative.

## 6. Motion
1. Motion only to show what changed or to guide attention — one deliberate moment beats
   effects on every element.
2. `prefers-reduced-motion` is always honoured.

## 7. Words (copy)
1. Plain words from the user's point of view: what a thing is or does, not how the system is
   built ("Notifications", not "Webhook config").
2. Active voice, second person, sentence case for headings and buttons.
3. Buttons say exactly what happens ("Save changes", "Add pet") — never "Submit" or "Continue".
   The same action keeps the same word through the whole flow.
4. Error messages state the problem and the fix; they don't apologise and are never vague.
5. Numerals for counts ("3 pets"); dates, times and numbers via `Intl` formats, never
   hard-coded.
6. `…` not `...`; curly quotes; non-breaking spaces in values like `10 MB`.
7. No filler, no marketing tone inside the product.

## 8. Navigation and state
1. Filters, tabs, pagination and open panels are reflected in the URL.
2. Links are real links (open in new tab works).
3. The browser back button does what the user expects.

## 9. Visual checks (qa)
1. For every UI task, qa looks at the page in a browser at phone (390 px) and desktop
   (1280 px) widths and records what it checked.
2. The page uses only theme tokens and shared components (`tailwind-guidelines.md` §1, §4).
