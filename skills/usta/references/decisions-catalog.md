# Decisions catalog

Common design decisions in small and mid-size web projects, with their
alternatives. Use an entry as a **checklist** for `why` mode and for labelling,
never as the answer: the answer comes from the user's code and history.
Search for the entry (Grep `D07` or a keyword); do not read the whole file.

Each entry: **Options** · **Choose** (when each one fits) · **Common default**
(what generated code and tutorials usually do) · **Typical ⚠️** · **Find it**
(signals to Grep or Glob for).

## Contents

1. Architecture and structure: D01-D05
2. Data: D06-D12
3. Frontend: D13-D18
4. API: D19-D23
5. Auth and security: D24-D27
6. Config, quality and operations: D28-D30

---

## 1. Architecture and structure

### D01 · Monolith vs modular monolith vs separate services
- **Options:** one deployable app · one app with strict internal modules · several services talking over the network.
- **Choose:** monolith for one team and one product; modular monolith when modules grow and need boundaries; services only when parts need separate scaling, deploys or teams.
- **Common default:** a monolith, which is usually right.
- **Typical ⚠️:** services split with a shared database; network calls inside loops; a "microservice" that every request needs anyway.
- **Find it:** several `package.json`/`pom.xml` with their own servers, `docker-compose.yml` services, HTTP clients calling internal hosts.

### D02 · Layer-based vs feature-based folders
- **Options:** `controllers/ services/ models/` (by kind) · `features/tasks/`, `features/auth/` (by feature) · a mix.
- **Choose:** layers for small projects and when "where does server code live" matters most; features when there are many features or owners.
- **Common default:** layers, often with a `utils/` or `lib/` catch-all.
- **Typical ⚠️:** a `utils/` file every layer imports (a hidden hub); feature folders that import each other's internals.
- **Find it:** top-level folder names under `src/`, hubs in `import_graph.py` output.

### D03 · Service layer vs logic in routes/controllers
- **Options:** handlers call the database directly · handlers call services that hold the rules · use cases / domain objects.
- **Choose:** direct calls for thin CRUD; a service layer once rules repeat, involve several tables, or need tests without HTTP.
- **Common default:** logic inside route handlers for JS projects; controller → service → repository for Spring.
- **Typical ⚠️:** the same rule copied into several handlers and drifting; services that only forward calls (empty layer); business rules in the UI.
- **Find it:** ORM calls inside `route.ts`, `app.get(...)` callbacks or `@RestController` methods; `*Service` classes.

### D04 · Framework API routes vs separate backend
- **Options:** Next.js route handlers / server actions · a separate Express/Nest/Spring API · a BaaS (Supabase, Firebase).
- **Choose:** framework routes when the web app is the only client; a separate backend for several clients (mobile, partners), heavy jobs or another language; BaaS for speed with simple rules.
- **Common default:** framework routes, or BaaS called straight from the browser.
- **Typical ⚠️:** BaaS without row-level security; secret keys in client code; duplicated validation in two apps.
- **Find it:** `src/app/api/**/route.ts`, `"use server"`, `@supabase/supabase-js` imports in client components, a `server/` or `backend/` folder.

### D05 · Dependency injection style (Spring and Nest)
- **Options:** constructor injection · field injection (`@Autowired` on fields) · manual `new`.
- **Choose:** constructor injection: required dependencies are explicit, fields can be `final`, tests can pass fakes.
- **Common default:** constructor injection in current guides; field injection in older tutorials.
- **Typical ⚠️:** field injection hiding a class with 8+ dependencies; `new SomeService()` inside a bean, bypassing the container (no transactions, no proxies).
- **Find it:** `@Autowired` on fields, `@RequiredArgsConstructor`, constructors in `@Service` classes.

## 2. Data

### D06 · ORM vs query builder vs raw SQL
- **Options:** ORM (Prisma, JPA/Hibernate, TypeORM, Sequelize) · query builder (Knex, Drizzle, jOOQ) · raw SQL driver (`pg`, `mysql2`, JDBC).
- **Choose:** ORM for CRUD-heavy apps and typed models; query builder for complex queries with type help; raw SQL for reporting, tuning, or tiny scripts.
- **Common default:** Prisma in Next.js, JPA in Spring, raw driver in small Express apps.
- **Typical ⚠️:** SQL built by string concatenation (injection, high); N+1 queries from lazy relations; selecting every column and sending it to the client.
- **Find it:** ORM in `libraries`, `schema.prisma`, `@Entity`, template strings containing `SELECT`/`WHERE`.

### D07 · Relational vs document database
- **Options:** PostgreSQL/MySQL/SQLite · MongoDB/Firestore · key-value (Redis) as a cache.
- **Choose:** relational when data has relations and needs constraints or transactions (most apps); documents for self-contained records read whole, or very flexible shapes.
- **Common default:** relational with an ORM; MongoDB in MERN tutorials.
- **Typical ⚠️:** documents that embed copies of other documents and drift; joins done by hand in loops; no indexes.
- **Find it:** `mongoose`, `mongodb`, `firebase` in libraries; `datasource` in `schema.prisma`; `spring.datasource.url`.

### D08 · Embedded vs server database
- **Options:** SQLite / H2 (a file or in memory) · PostgreSQL/MySQL server · managed cloud database.
- **Choose:** embedded for prototypes, tests, single-server apps with modest writes; a server database for concurrent writers, several app instances or serverless hosting.
- **Common default:** SQLite or H2 locally, "switch later".
- **Typical ⚠️:** SQLite on serverless or ephemeral disks (data lost on redeploy); H2-only SQL that fails on Postgres; tests on H2 while production runs Postgres.
- **Find it:** `provider = "sqlite"`, `file:./dev.db`, `jdbc:h2:`, `*.db` files.

### D09 · How the schema changes: migrations vs push vs auto-DDL
- **Options:** versioned migrations (`prisma migrate`, Flyway, Liquibase) · schema push (`prisma db push`) · ORM auto-DDL (`ddl-auto=update`, `synchronize: true`).
- **Choose:** migrations for anything with real data or more than one environment; push/auto-DDL only for prototypes.
- **Common default:** `db push` or `ddl-auto=update`, because it needs no files.
- **Typical ⚠️:** auto-DDL in production (silent column drops or partial changes, high); migrations edited after being applied; no migration history in git.
- **Find it:** `prisma/migrations/`, `db/migration/V1__*.sql`, `ddl-auto`, `synchronize`, `db push` in scripts.

### D10 · Primary keys: auto-increment vs UUID/cuid
- **Options:** integer sequence · UUID v4/v7 · cuid/nanoid strings.
- **Choose:** integers for internal tables and compact indexes; random IDs when IDs appear in URLs, are created offline, or must not be guessable.
- **Common default:** `cuid()` in Prisma examples, `IDENTITY` in JPA.
- **Typical ⚠️:** guessable integer IDs plus a missing ownership check (IDOR made easy); random IDs treated as a security control instead of a real check.
- **Find it:** `@id @default(...)`, `@GeneratedValue`, `/:id` routes.

### D11 · Hard delete vs soft delete
- **Options:** `DELETE` the row · a `deletedAt`/`active` flag · archive table.
- **Choose:** hard delete by default; soft delete when users expect undo, or audit/legal rules require history.
- **Common default:** hard delete.
- **Typical ⚠️:** soft delete where some queries forget the filter (deleted data shows up); unique constraints that block re-creating a soft-deleted record; deletes without cascade rules.
- **Find it:** `deletedAt`, `isDeleted`, `onDelete: Cascade`, `@SQLDelete`.

### D12 · Transactions and concurrent writes
- **Options:** no transaction · a transaction around multi-step writes · optimistic locking (version column) · pessimistic locks · atomic SQL (`UPDATE ... SET n = n - 1 WHERE n > 0`).
- **Choose:** a transaction whenever two writes must both happen; optimistic locking for user edits; atomic updates for counters and stock.
- **Common default:** none: read, check in code, then write.
- **Typical ⚠️:** check-then-act races (two users take the last item, medium-high); `@Transactional` on a private method or a self-call (no effect in Spring); multi-step writes left half done on error.
- **Find it:** `$transaction`, `@Transactional`, `@Version`, `BEGIN`, read-modify-write sequences.

## 3. Frontend

### D13 · Rendering: SSR vs CSR vs SSG/ISR
- **Options:** render on the server per request · render in the browser (SPA) · pre-render at build time, optionally revalidated.
- **Choose:** SSR/server components for personalised pages and SEO; CSR for app-like dashboards behind login; SSG/ISR for content that rarely changes.
- **Common default:** in Next.js App Router, server components; `"use client"` added widely once hooks appear.
- **Typical ⚠️:** `"use client"` at the top of a layout (the whole tree ships to the browser); secrets or DB calls in client components; personalised pages cached as static.
- **Find it:** `"use client"`, `export const dynamic`, `revalidate`, `getServerSideProps`, Vite `index.html`.

### D14 · Client state: local vs Context vs store library
- **Options:** `useState` in the component · React Context · Zustand/Redux Toolkit/Jotai · server-state cache (D15).
- **Choose:** local state first; Context for rarely changing values (theme, user); a store when many distant components update shared state.
- **Common default:** Zustand or Context; Redux in older tutorials.
- **Typical ⚠️:** server data copied into a global store and going stale; one big Context re-rendering the whole app; store state mutated directly.
- **Find it:** `create(` from `zustand`, `createSlice`, `createContext`, `Provider` in layouts.

### D15 · Data fetching on the client
- **Options:** `fetch` in `useEffect` · server components / loaders · TanStack Query / SWR · store actions that call `fetch`.
- **Choose:** server-side fetching when possible; a query library when the client needs caching, refetching and loading/error states.
- **Common default:** `fetch` inside `useEffect` or inside store actions.
- **Typical ⚠️:** no error handling (spinner forever); race conditions on fast navigation; no `res.ok` check before `res.json()`.
- **Find it:** `useEffect(` with `fetch`, `useQuery`, `useSWR`, `fetch("/api/`.

### D16 · Styling approach
- **Options:** Tailwind · CSS Modules · global CSS · CSS-in-JS (styled-components, Emotion) · component library (MUI, shadcn/ui).
- **Choose:** any is fine; consistency matters more. CSS-in-JS needs extra care with server components.
- **Common default:** Tailwind plus shadcn/ui.
- **Typical ⚠️:** rarely ⚠️; at most a maintainability note when three styling systems are mixed. Style choices are usually 🤷.
- **Find it:** `tailwind.config.*`, `*.module.css`, `styled.`, `@mui/`.

### D17 · Forms: controlled inputs vs form library vs native forms
- **Options:** `useState` per field · React Hook Form/Formik · native `<form action>` with server actions.
- **Choose:** controlled for 1-3 fields; a form library for many fields and validation; server actions when progressive enhancement matters.
- **Common default:** controlled inputs; React Hook Form plus zod for bigger forms.
- **Typical ⚠️:** validation only in the browser (D20); double submits with no disabled state; errors swallowed.
- **Find it:** `onChange={e => set`, `useForm`, `<form action=`.

### D18 · Optimistic update vs wait for the server
- **Options:** update the UI first and roll back on error · wait for the response · refetch after mutation.
- **Choose:** optimistic for fast, rarely failing actions (toggle, like); wait for actions that can fail or cost money.
- **Common default:** optimistic update without rollback.
- **Typical ⚠️:** no rollback when the request fails, so the UI lies (medium); no `res.ok` check, so failures look like successes.
- **Find it:** state set before `await fetch`, `onMutate`, `useOptimistic`.

## 4. API

### D19 · REST vs GraphQL vs tRPC vs server actions
- **Options:** REST resources · one GraphQL endpoint · tRPC typed procedures · Next.js server actions.
- **Choose:** REST for public or multi-client APIs; GraphQL when many clients need different shapes; tRPC/server actions when client and server are one TypeScript codebase.
- **Common default:** REST-style route handlers; server actions in newer Next.js code.
- **Typical ⚠️:** server actions without auth checks (they are public endpoints, high); GraphQL without depth limits.
- **Find it:** `route.ts`, `@RestController`, `graphql`, `@trpc/`, `"use server"`.

### D20 · Validation: where input is checked
- **Options:** schema on the server (zod, Joi, Bean Validation) · manual `if` checks · client-only · none.
- **Choose:** always validate on the server; client validation is for user experience only.
- **Common default:** client-side checks, plus zod in Next.js or `@Valid` in Spring.
- **Typical ⚠️:** client-only validation (anyone can call the API directly, medium-high); `@Valid` missing on a `@RequestBody`; validated object ignored and raw body used.
- **Find it:** `z.object`, `safeParse`, `@Valid`, `@NotBlank`, `req.body.` used directly.

### D21 · Error-handling strategy
- **Options:** central handler (`@RestControllerAdvice`, Express error middleware, `error.tsx`) · `try/catch` in each handler · none.
- **Choose:** one central place that maps errors to status codes and logs them; local `try/catch` only to recover or add context.
- **Common default:** `try/catch` with `console.log` everywhere, or nothing.
- **Typical ⚠️:** stack traces or SQL errors sent to clients; unhandled promise rejections crashing Node; catch blocks that hide the error and return 200.
- **Find it:** `@ControllerAdvice`, `app.use((err, req, res, next)`, `error.tsx`, empty `catch {}`.

### D22 · Response shape: entities vs DTOs
- **Options:** return database rows/entities directly · map to DTOs/response types · `select` only needed fields.
- **Choose:** DTOs or explicit `select` once entities hold anything private, or when the API is public.
- **Common default:** return the whole entity.
- **Typical ⚠️:** password hashes, emails or internal IDs leaking in JSON (high if secret); JPA lazy-loading errors or infinite recursion during serialisation.
- **Find it:** `findMany()` without `select` returned as JSON, `ResponseEntity<Entity>`, `record ...Response`.

### D23 · Pagination and list limits
- **Options:** none · offset/limit · cursor/keyset.
- **Choose:** offset for small tables and page numbers; cursor for feeds, large or fast-changing tables.
- **Common default:** no pagination.
- **Typical ⚠️:** unbounded lists that grow forever (slow pages, memory, low → medium as data grows); `limit` taken from the query string with no maximum.
- **Find it:** `findMany` with no `take`, `Pageable`, `LIMIT`, `?page=`.

## 5. Auth and security

### D24 · Session cookie vs JWT
- **Options:** server session (ID in a cookie, data on the server) · signed cookie holding the session · JWT in a cookie · JWT in `localStorage`.
- **Choose:** cookie-based sessions for browser apps (revocable, `HttpOnly`); JWTs for stateless APIs and service-to-service calls.
- **Common default:** JWT in `localStorage`, or a library-managed session (NextAuth/Auth.js).
- **Typical ⚠️:** tokens in `localStorage` (readable by any XSS); no expiry or no expiry check; a hardcoded signing secret; cookies without `HttpOnly`/`Secure`/`SameSite`.
- **Find it:** `jsonwebtoken`, `jose`, `cookies().set`, `localStorage.setItem("token"`, `express-session`.

### D25 · Build auth vs use a library or provider
- **Options:** hand-written login and sessions · framework library (Auth.js, Spring Security, Passport) · hosted provider (Clerk, Auth0, Cognito, Supabase Auth).
- **Choose:** a library or provider unless learning is the goal; hand-written only with hashing, expiry, rate limits and CSRF covered.
- **Common default:** hand-written in small projects; Spring Security in Spring.
- **Typical ⚠️:** plaintext or fast-hashed passwords (D26); no rate limit on login; comparing secrets with `===` instead of a constant-time compare.
- **Find it:** `/login` handlers, `bcrypt`, `SecurityFilterChain`, `next-auth`, `@clerk/`.

### D26 · Password storage
- **Options:** bcrypt/argon2/scrypt · SHA-256 or MD5 · plaintext.
- **Choose:** argon2id or bcrypt with a sensible cost. Nothing else.
- **Common default:** bcrypt, though small demos often store plaintext.
- **Typical ⚠️:** plaintext or fast hashes (one leak exposes every password, high); a hand-made salt scheme.
- **Find it:** `password` columns, `bcrypt.hash`, `PasswordEncoder`, `createHash("sha256")` near passwords.

### D27 · Authorization: who may touch which record
- **Options:** checks in each handler (`where: { id, ownerId }`) · a policy/service layer · database row-level security · framework annotations (`@PreAuthorize`).
- **Choose:** one consistent place; query by owner so a non-owner gets "not found".
- **Common default:** a login check only ("is someone signed in?") with no ownership check.
- **Typical ⚠️:** IDOR: any signed-in user can read, change or delete another user's record by ID (high); admin routes with no role check; CORS `*` on a credentialed API.
- **Find it:** handlers that use `params.id` without the user ID, `@PreAuthorize`, `allowedOrigins("*")`, `cors()` with no options.

## 6. Config, quality and operations

### D28 · Environment and secrets management
- **Options:** `.env` read directly via `process.env` everywhere · a validated config module (zod, `@ConfigurationProperties`) · a secrets manager.
- **Choose:** one config module that validates at startup; `.env.example` with names only; real secrets in the host's secret store.
- **Common default:** `process.env.X` scattered across files, sometimes with a fallback value.
- **Typical ⚠️:** hardcoded fallback secrets (`|| "dev-secret"`, high in production); secrets in `NEXT_PUBLIC_`/`VITE_` variables (shipped to every browser); a tracked `.env`.
- **Find it:** `process.env.`, `import.meta.env.`, `@Value("${`, `application.properties`, `.env.example`. Never open `.env` files.

### D29 · Logging and observability
- **Options:** `console.log`/`System.out` · a structured logger (pino, winston, SLF4J/Logback) · plus metrics/tracing.
- **Choose:** a logger with levels as soon as the app runs anywhere but your laptop.
- **Common default:** `console.log`.
- **Typical ⚠️:** logging passwords, tokens or full request bodies (medium-high); `printStackTrace()` instead of logging; no request IDs.
- **Find it:** `console.log`, `pino`, `winston`, `LoggerFactory`, `e.printStackTrace()`.

### D30 · Testing strategy
- **Options:** none · unit tests for pure logic · integration tests through HTTP and a real database · end-to-end browser tests.
- **Choose:** integration tests for the main flows first, unit tests for rules with many cases, a few e2e tests for critical paths.
- **Common default:** none, or a sample test that does not test the app.
- **Typical ⚠️:** rarely ⚠️ on its own; a maintainability note when risky logic (money, permissions) has no test. Tests that hit production services are ⚠️.
- **Find it:** `__tests__/`, `*.test.ts`, `src/test/java`, `vitest`, `jest`, `@SpringBootTest`, CI workflows.
