---
name: nestjs-add-feature
description: "Build one complete backend feature inside an existing module \u2014 shared Zod schema, controller route(s), service logic with ownership checks, repository queries, mapper functions and tests. Use when a task creates a new capability such as \"create pet\" or \"list my pets\"."
---

# Backend — scaffold a feature

Follows `typescript-guidelines.md`, `nestjs-guidelines.md` (§2 layers, §4 API design, §5 validation,
§6 mapping, §7 auth) and `postgres-typeorm-guidelines.md` (§1 database). Steps only.

## Inputs
- `project.yaml > stack` and `conventions` (validation tool, types package, decorators).
- The task, its `proves` acceptance criteria, and the tech-design sections it cites
  (endpoints, request/response fields, errors, who can call it, tables used).
- The module must already exist (else use `nestjs-add-module` first).

## Steps
1. **Check** — read the module's existing files and one similar feature. Confirm every
   endpoint, field and error is in the locked tech design; anything missing → spec gap, stop.
2. **Schemas** — with the project's validation tool (`stack.validation`), add request schemas
   and response types with limits. If `conventions.types_package` exists, put them there and
   export them from its public entry.
3. **Bind schemas** — no DTO classes: the controller uses the schemas directly
   (`@Body({ schema })`, `@Param('id', { schema })`, query the same), types from `z.infer`.
4. **Repository** — add the query methods the feature needs. Only here may queries live.
   Use indexed lookups; avoid N+1; use a transaction when several writes belong together.
5. **Service** — implement the business rules:
   - take the current user id as a parameter (never from the body);
   - check ownership on every user-owned record → "not yours" throws the not-found error;
   - throw the API's standard errors with the error codes from the tech design;
   - return mapped data, never entities.
6. **Mapper** — add explicit functions per response shape (`toPetResponse`, `toPublicPet`);
   list every field.
7. **Controller** — one method per endpoint: route, the public-route decorator only if designed as public,
   schemas for body/params/query, the current-user decorator for the user, call one service method, set
   the designed status code.
8. **Tests** (see `vitest-write-unit`) — service: happy path, each designed error, ownership
   (other user's record → not found); mapper: public shape never contains private fields;
   schema: limits reject bad input.
9. **Run** typecheck, lint and unit tests.

## Example — service method shape
```ts
async getPet(userId: string, petId: string): Promise<PetResponse> {
  const pet = await this.petsRepository.findById(petId);
  if (!pet || pet.ownerId !== userId) throw new NotFoundError('PET_NOT_FOUND');
  return toPetResponse(pet);
}
```

## Done when
- Every endpoint in the task responds as designed (status, body, errors); tests for the happy
  path, every designed error and the ownership check pass; typecheck and lint are clean.

## Never
- Logic or queries in the controller; queries in the service.
- Return an entity; spread an entity into a response.
- Add fields, endpoints or errors that are not in the tech design.
