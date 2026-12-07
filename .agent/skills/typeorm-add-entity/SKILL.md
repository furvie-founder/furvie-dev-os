---
name: typeorm-add-entity
description: "Create or change a TypeORM entity exactly as the locked tech design's data section says \u2014 UUID id, timestamps, snake_case columns, relations, delete rules, indexes and unique constraints. Use for any task that adds or changes a table; follow it with typeorm-add-migration."
---

# Database — scaffold an entity

Follows `typescript-guidelines.md` and `postgres-typeorm-guidelines.md` (§1 database). Steps only.

## Inputs
- The tech-design data section for this table: columns (type, nullable, default, purpose,
  personal data), relations and delete behaviour, indexes, unique rules, soft-delete or not.

## Steps
1. **Check** — read existing entities for the current pattern and the data source config to
   see how entities are registered. Confirm the table and every column are in the locked tech
   design; anything missing → spec gap, stop.
2. **File** — `modules/<module>/entities/<entity>.entity.ts`, one entity per file, class name
   singular PascalCase (`Pet`), table name plural snake_case (`pets`).
3. **Columns**
   - `id`: UUID primary key, generated.
   - `createdAt` / `updatedAt` → `created_at` / `updated_at`, set automatically.
   - `deletedAt` → `deleted_at` only if the design says soft-delete.
   - Every other column: explicit type, `nullable` exactly as designed, default as designed,
     explicit snake_case column name.
4. **Relations** — as designed, with the designed `onDelete` behaviour; foreign key column
   declared explicitly (e.g. `ownerId` → `owner_id`) and indexed.
5. **Indexes and unique rules** — exactly the ones in the design.
6. **Register** — add the entity to its module's `TypeOrmModule.forFeature([...])` and wherever
   the data source loads entities, following the existing pattern.
7. **Next** — generate the migration with `typeorm-add-migration` (same task or the next one,
   as planned).
8. **Run** typecheck and lint.

## Example
```ts
@Entity({ name: 'pets' })
@Index(['ownerId'])
export class Pet {
  @PrimaryGeneratedColumn('uuid') id!: string;
  @Column({ name: 'owner_id', type: 'uuid' }) ownerId!: string;
  @Column({ name: 'name', type: 'varchar', length: 40 }) name!: string;
  @Column({ name: 'is_public', type: 'boolean', default: false }) isPublic!: boolean;
  @CreateDateColumn({ name: 'created_at', type: 'timestamptz' }) createdAt!: Date;
  @UpdateDateColumn({ name: 'updated_at', type: 'timestamptz' }) updatedAt!: Date;
}
```

## Done when
- The entity matches the tech design line by line; typecheck and lint pass.

## Never
- Add a column, relation, index or default that is not in the tech design.
- Rely on TypeORM's default column naming — always set the snake_case name.
- Turn on `synchronize` anywhere; schema changes only through migrations.
