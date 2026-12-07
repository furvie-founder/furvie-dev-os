---
name: vitest-write-unit
description: "Write Vitest unit tests for backend services, Zod schemas, mappers and helpers \u2014 happy path, every designed error, ownership checks, private-field leaks \u2014 using fakes instead of real network, database, email or storage. Use whenever a task adds or changes logic."
---

# Testing — write unit tests

Follows `typescript-guidelines.md` §13. Steps only.

## What to test (in this order)
1. **Service methods** — happy path; every error listed in the tech design; ownership
   ("another user's record → not found"); edge cases from the spec (empty, max length, limits).
2. **Mappers** — every field mapped; public mappers never contain private fields (assert the
   exact key list).
3. **Zod schemas** — valid input passes; each limit rejects bad input with the right message.
4. **Helpers** — pure functions: normal, edge and error inputs.

Controllers and repositories are covered by **route tests** (below) and end-to-end tests, not
with separate unit tests, unless the task says otherwise.

## Route tests (API against a real database)
- One test per new route and its main errors: Supertest on `app.getHttpServer()` with the real
  `AppModule` (set up through the same `configureApp(app)` as `main.ts`) — no port needed.
- A fresh Postgres database or schema per test file (Vitest runs files in parallel), with the
  migrations applied; drop it afterwards; `afterAll(() => app.close())`.
- Assert what the client sees: exact status code, body, headers.
- Global guards are overridable only if registered as the class plus
  `{ provide: APP_GUARD, useExisting: Guard }`; then `.overrideProvider(Guard)`.
- Sign test users in cheaply (a session or token made in the test), but keep one test that
  signs in through the real route.
- Time-dependent code (expiry, rate windows, reminders): inject a clock; never sleep.

## Steps
1. **Check** — read the code under test and one existing test file for the project's pattern
   (setup, fakes, naming).
2. **File** — next to the code: `pets.service.spec.ts`.
3. **Fakes** — replace repositories, other modules' services, email, storage and clock with
   simple fakes or `vi.fn()`; no real network, database, email or file storage in unit tests.
4. **Structure** — `describe('<Class or function>')` → `it('<behaviour in plain words>')`;
   arrange / act / assert; one behaviour per test.
5. **Link to the spec** — when a test proves an acceptance criterion, put its id in the name:
   `it('AC-3: returns 404 when the pet belongs to another owner')`.
6. **Run** the tests; they must pass, and must fail if the rule they check is removed
   (quickly verify one by breaking the rule locally, then restore).

## Example
```ts
describe('PetsService.getPet', () => {
  it('AC-3: throws not found when the pet belongs to another owner', async () => {
    repo.findById.mockResolvedValue(makePet({ ownerId: 'other-user' }));
    await expect(service.getPet('me', 'pet-1')).rejects.toThrow(NotFoundError);
  });
});
```

## Done when
- Every designed error and the ownership rule have a passing test; public mappers have a
  "no private fields" test; all tests pass.

## Never
- Call real services, networks or databases in unit tests.
- Test implementation details (private methods, call order) instead of behaviour.
- Leave `.only` or `.skip` in committed tests.
