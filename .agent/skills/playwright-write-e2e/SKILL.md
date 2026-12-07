---
name: playwright-write-e2e
description: "Write a Playwright end-to-end test for a real user journey across the running apps and API \u2014 seeded test data, stable selectors, one journey per test, clean-up. Use for the core journeys an acceptance criterion describes (e.g. sign up \u2192 add pet \u2192 open showcase) and for the final \"check all acceptance criteria\" task."
---

# Testing — write an end-to-end test

Follows `typescript-guidelines.md` §13. Steps only.

## Inputs
- The acceptance criteria that describe a journey, and the apps involved (from `project.yaml`).

## Steps
1. **Check** — read the existing Playwright config and one existing e2e test. Confirm the apps
   and API can run locally and the test seed (`typeorm-add-seed`) exists.
2. **File** — in the project's e2e folder, one file per journey: `add-pet.e2e.ts`.
3. **Test data** — start from seeded test data or create it through the UI/API inside the
   test; each test creates its own unique data (e.g. random email) so tests never depend on
   each other.
4. **Selectors** — use roles and visible labels (`getByRole`, `getByLabel`); add
   `data-testid` only when there is no stable role or label. Never CSS classes or text that
   changes often.
5. **Journey** — follow the acceptance criterion step by step; assert what the user sees at
   each important step, not only the end.
6. **Waiting** — rely on Playwright's auto-waiting and web-first assertions; never fixed
   sleeps.
7. **Mobile** — run core journeys at a phone viewport as well as desktop.
8. **Clean-up** — remove data the test created, or use data that is safe to leave locally.
9. **Run** the test three times; it must pass every time (no flakiness).

## Example
```ts
test('AC-1: owner adds a pet and sees its showcase page', async ({ page }) => {
  await signUpAsNewOwner(page);
  await page.getByRole('button', { name: 'Add pet' }).click();
  await page.getByLabel('Pet name').fill('Bruno');
  await page.getByRole('button', { name: 'Save' }).click();
  await expect(page.getByRole('heading', { name: 'Bruno' })).toBeVisible();
});
```

## Done when
- The journey test passes three runs in a row, on phone and desktop viewports.

## Never
- Fixed waits (`waitForTimeout`).
- Tests that depend on another test's data or order.
- Real third-party services (email, payments) — use the test doubles the project provides.
