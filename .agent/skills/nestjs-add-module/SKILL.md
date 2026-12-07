---
name: nestjs-add-module
description: "Create a new NestJS module (a domain area such as pets or codes) in the API app and wire it in. Use when a task in tasks.yaml names this skill, or when the locked tech design introduces a new backend module."
---

# Backend — scaffold a module

Follows `typescript-guidelines.md` and `nestjs-guidelines.md`
(§1 layout, §2 layers, §3 boundaries). This skill gives the steps only.

## Inputs
- The task in `tasks.yaml` and the tech-design section it cites (module name, responsibility,
  what it exports, which modules it uses).
- API app path from `project.yaml > apps` (the app with `kind: nestjs`).

## Steps
1. **Check** — confirm the module is in the locked tech design and no module with that name or
   job already exists (`modules/`). If either fails → spec gap, stop.
2. **Create the folder** `src/modules/<name>/` (plural, kebab-case).
3. **Module file** `<name>.module.ts`:
   - `imports`: TypeORM feature entities of this module, and only the modules whose exported
     services the design says it uses.
   - `providers`: service, repository.
   - `controllers`: controller (omit if the module has no routes).
   - `exports`: the service only (and only if another module needs it).
4. **Empty layers** — `<name>.controller.ts`, `<name>.service.ts`, `<name>.repository.ts`,
   `<name>.mapper.ts` with the class/functions declared and no methods yet. Named exports.
5. **Register** the module in `app.module.ts` imports.
6. **Smoke test** `<name>.module.spec.ts`: the testing module compiles with this module.
7. **Run** the project's typecheck, lint and unit tests (`project.yaml > commands`).

## Example (`pets`)
```ts
@Module({
  imports: [TypeOrmModule.forFeature([Pet])],
  controllers: [PetsController],
  providers: [PetsService, PetsRepository],
  exports: [PetsService],
})
export class PetsModule {}
```

## Done when
- The app starts with the module registered; the smoke test, typecheck and lint pass.

## Never
- Export a repository or entity from a module.
- Add a module that is not in the locked tech design.
- Add an `index.ts` barrel inside the module.
