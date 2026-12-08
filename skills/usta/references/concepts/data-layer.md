# Concept cards: data layer

How the project stores, reads and changes data. Use a card's **Signals** to
search the project, then teach from what you find.

Card fields: **What** · **Signals** · **Common mistakes** · **Alternatives** ·
**Related** (decisions-catalog IDs).

## Contents

1. ORM
2. Schema and migrations
3. Repository pattern
4. Transactions
5. N+1 queries
6. Indexes and constraints
7. Connection handling
8. Entities vs DTOs
9. SQL injection and parameters
10. Seed data and test data

---

## 1. ORM (Object-Relational Mapper)

- **What:** a library that maps tables to classes or typed objects and writes SQL for you: Prisma, JPA/Hibernate, TypeORM, Sequelize, Drizzle (closer to a query builder).
- **Signals:** `schema.prisma`, `@Entity`, `@Table`, `extends Model`, `prisma.<model>.findMany`, `JpaRepository`.
- **Common mistakes:** loading whole tables then filtering in code; relying on lazy loading inside loops (card 5); not knowing what SQL is produced.
- **Alternatives:** query builder; raw SQL with parameters.
- **Related:** D06.

## 2. Schema and migrations

- **What:** the schema defines tables and columns; migrations are versioned scripts that move a database from one schema version to the next, in order.
- **Signals:** `prisma/migrations/`, `src/main/resources/db/migration/V1__*.sql` (Flyway), `changelog` (Liquibase), `migrations/` (Knex, Sequelize), `ddl-auto`, `db push`.
- **Common mistakes:** auto-DDL in production; editing an applied migration; schema changed by hand on the server; no migrations in git.
- **Alternatives:** schema push for prototypes; auto-DDL for throwaway demos.
- **Related:** D09.

## 3. Repository pattern

- **What:** one object per aggregate (for example `BookRepository`) that hides how data is fetched and saved. The rest of the code asks the repository, not the database.
- **Signals:** `*Repository` interfaces or classes; Spring Data derived methods (`findByIsbn`); JS files like `taskRepo.ts`.
- **Common mistakes:** a repository that only wraps the ORM one-to-one (no gain); business rules inside repositories; services that bypass the repository for "just this one query".
- **Alternatives:** call the ORM directly from services or handlers (common with Prisma).
- **Related:** D03, D06.

## 4. Transactions

- **What:** a group of writes that succeed or fail together. The database also isolates concurrent transactions to a configured degree.
- **Signals:** `prisma.$transaction`, `@Transactional`, `BEGIN`/`COMMIT`, `sequelize.transaction`.
- **Common mistakes:** multi-step writes with no transaction; check-then-write races; Spring `@Transactional` on private methods or internal calls (ignored because of proxies); long transactions that wrap HTTP calls.
- **Alternatives:** atomic single statements; optimistic locking with a version column.
- **Related:** D12.

## 5. N+1 queries

- **What:** one query for a list, then one more query per item: 1 + N round trips.
- **Signals:** ORM calls inside `for`/`map`/`forEach`; JPA relations with lazy loading accessed in loops; `await` inside loops.
- **Common mistakes:** invisible in development with 5 rows, slow with 5,000.
- **Alternatives:** eager loading (`include`, `JOIN FETCH`, `@EntityGraph`); one query with `IN (...)`; batching.
- **Related:** D06, D23.

## 6. Indexes and constraints

- **What:** indexes make lookups fast; constraints (unique, foreign key, not null, check) let the database reject bad data.
- **Signals:** `@@index`, `@unique`, `@relation`, `@Column(unique = true)`, `CREATE INDEX`, `REFERENCES`.
- **Common mistakes:** uniqueness checked only in code (races allow duplicates); no index on columns used in `WHERE` or foreign keys; no `onDelete` rule.
- **Alternatives:** none worth teaching as equal: constraints belong in the database, code checks are for friendly messages.
- **Related:** D12.

## 7. Connection handling

- **What:** how the app opens and reuses database connections (a pool or a single shared client).
- **Signals:** `new PrismaClient()` (and the `globalThis` trick for dev hot reload), `pg.Pool`, `spring.datasource.hikari.*`, `mongoose.connect`.
- **Common mistakes:** a new client per request (connection exhaustion); hot reload creating many clients in dev; serverless functions without a pooler.
- **Alternatives:** a pooler such as PgBouncer or a managed proxy; a driver adapter built for serverless.
- **Related:** D08.

## 8. Entities vs DTOs

- **What:** entities mirror the database; DTOs (data transfer objects) are the shapes the API accepts and returns.
- **Signals:** `*Request`/`*Response` classes or records; `select:` in Prisma; hand-written types in `src/types/` next to an ORM schema.
- **Common mistakes:** returning entities with private fields; JPA entities serialised with lazy relations (errors or loops); two type definitions that drift apart.
- **Alternatives:** return entities for internal, trusted callers; generate client types from the schema or an OpenAPI spec.
- **Related:** D22.

## 9. SQL injection and parameters

- **What:** user input concatenated into SQL can change the query. Parameters send input separately from the SQL text.
- **Signals:** template literals or `+` containing `SELECT`, `WHERE`, `ORDER BY`; `$queryRawUnsafe`; `createNativeQuery("..." + x)`; `?`/`$1`/`:name` placeholders (safe).
- **Common mistakes:** concatenated `WHERE` clauses; dynamic `ORDER BY` from the query string; trusting ORM "raw" helpers that are not parameterised.
- **Alternatives:** parameterised queries; ORM methods; an allow-list for column names.
- **Related:** D06. Any concatenation of user input into SQL is ⚠️ high.

## 10. Seed data and test data

- **What:** scripts that fill the database with starting or example data.
- **Signals:** `prisma/seed.ts`, `"prisma": { "seed": ... }` in `package.json`, `data.sql`, `CommandLineRunner` seeders, fixtures.
- **Common mistakes:** seeds that run in production; real personal data in seeds; seed passwords stored in plaintext.
- **Alternatives:** factories in tests; migrations for required reference data.
- **Related:** D09.
