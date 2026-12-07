---
name: vitest-write-component
description: "Write Vitest + Testing Library tests for React UI — client components, shared ui-package components, forms and Server Actions — querying by role and label like a user, with user-event, faked API calls, every state (loading, empty, error, success) and accessibility checks. Use whenever a task adds or changes UI behaviour in a Next.js app or the ui package."
---

# Testing — write component tests

Follows `typescript-guidelines.md` §13, `react-guidelines.md` §7 and `ui-guidelines.md`.
Backend logic uses `vitest-write-unit`; full journeys across apps use `playwright-write-e2e`.
Steps only.

## What to test (in this order)
1. **Behaviour the user sees and does** — what is shown for the given data, what happens on
   click, type, submit; the AC the task proves.
2. **Every state** — loading, empty, error (with the designed message), success, long and short
   content (`ui-guidelines.md` §4).
3. **Forms** — required fields, each schema limit, server error codes shown next to the right
   field, pending state ignores repeat clicks, focus moves to the first error.
4. **Accessibility basics** — controls have accessible names (found by role + name), dialogs
   have a title, errors are announced, everything reachable by keyboard (`user.tab()`).
5. **Server Actions** — rejected without a session, rejected with invalid input, calls the API
   with the validated data, maps API error codes, revalidates on success.
6. **Shared components (ui package)** — each variant renders, disabled and invalid states, the
   keyboard behaviour it promises.

Async server components (pages that fetch on the server) are covered by end-to-end tests, not
here — test the client parts and helpers they use.

## Steps
1. **Check** — read the component, one existing test in the same app or package, and the test
   setup (Vitest config with jsdom, Testing Library, `@testing-library/user-event`,
   `@testing-library/jest-dom` matchers).
2. **File** — next to the component: `pet-card.test.tsx`.
3. **Render** — with the providers the app uses (one shared `renderWithProviders` helper per
   app, created if missing — never copied into each test).
4. **Query like a user** — `getByRole` with name, `getByLabelText`, `getByText` for visible copy;
   `getByTestId` only when nothing else is stable. Never query by CSS class or component
   internals.
5. **Act like a user** — `userEvent.setup()` and `await user.click / type / tab / keyboard`;
   no `fireEvent` for things a user does.
6. **Fake the edges** — `lib/api/` functions, the session helper, the router and the clock are
   faked with `vi.mock` / `vi.fn()`; no real network, no real API, no timers left running
   (`vi.useFakeTimers()` only when time matters, restored after).
7. **Wait correctly** — `findBy…` / `waitFor` for async UI; never fixed sleeps.
8. **Link to the spec** — put the AC id in the test name when it proves one:
   `it('AC-4: shows "Pet name is required" next to the name field')`.
9. **Run** the tests; they pass and fail if the behaviour is removed (check one by breaking it
   locally, then restore).

## Example
```tsx
it('AC-2: shows the field error from the API and focuses it', async () => {
  vi.mocked(addPet).mockRejectedValue(new ApiError('PET_NAME_TAKEN')); // typed error from lib/api
  const user = userEvent.setup();
  renderWithProviders(<AddPetForm />);
  await user.type(screen.getByLabelText('Pet name'), 'Bruno');
  await user.click(screen.getByRole('button', { name: 'Add pet' }));
  const field = await screen.findByLabelText('Pet name');
  expect(field).toHaveAttribute('aria-invalid', 'true');
  expect(field).toHaveFocus();
  expect(screen.getByText('You already have a pet with this name.')).toBeVisible();
});
```

## Done when
- Every behaviour and state the task adds has a passing test, written from the user's side; no
  test touches the network; all tests pass.

## Never
- Snapshot tests as the only check of a component.
- Test implementation details (state values, hook calls, class names).
- Leave `.only` / `.skip`, real timers or mocks leaking between tests.
