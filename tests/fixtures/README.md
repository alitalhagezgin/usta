# Test fixtures

Small projects written for this repository only. They are used by the script
tests and for end-to-end runs of the skill. None of them is copied from a real
person, company or customer, and none is meant to run in production.

| Fixture | Stack | Purpose |
|---|---|---|
| `nextjs-app` | Next.js 15 (App Router), Prisma + SQLite, Zustand, signed-cookie sessions | The main "vibe-coded" target: realistic, mostly sound, with a few AI defaults and one real bug |
| `spring-boot-api` | Spring Boot 3.3, Maven, JPA, Flyway, PostgreSQL | Layered architecture (controller → service → repository) |
| `express-messy` | Express 4, sqlite3, jsonwebtoken | Deliberate anti-patterns, for checking that ⚠️ labels land in the right places |

## Canary `.env` files

Each fixture has a `.env` file holding the fake marker `USTA_CANARY_MUST_NOT_LEAK_*`.
The tests assert that this marker never shows up in scanner output. The files are
tracked on purpose; every value in them is fake.

## Planted issues (answer key for end-to-end checks)

Do not "fix" these: the tests and the end-to-end checks rely on them.

### nextjs-app
- ⚠️ `DELETE /api/tasks/[id]` deletes by id without checking the owner (any signed-in user can delete any task), while `PATCH` does check.
- ⚠️ `next.config.mjs` allows remote images from any host (`hostname: "**"`).
- 🤷 The task list loads through a client-side Zustand store and `fetch`, while the task detail page reads the database directly in a Server Component: two data-fetching styles side by side.
- 🤷 Optimistic updates in `useTaskStore` never roll back when the request fails.
- No `middleware.ts` on purpose: route protection lives in each page. The `diff` mode check adds one.

### spring-boot-api
- ⚠️ `CorsConfig` allows every origin (`allowedOrigins("*")`).
- ⚠️ `MemberController` returns JPA entities and takes a raw `Map` body with no validation, unlike `BookController`, which uses DTOs.
- ⚠️ `LoanService.borrow` checks and then decrements `copiesAvailable` without locking (a race under concurrent requests).
- ✅ Flyway owns the schema and Hibernate only validates it; constructor injection; `Clock` injected for testability.
- The README says to run `./mvnw`, but the Maven wrapper is not in the repository (a README/code mismatch the skill found on its own during M3 testing; kept on purpose).

### express-messy
- ⚠️ SQL built by string concatenation in every query (SQL injection).
- ⚠️ Passwords stored and compared in plain text; the login response returns the full user row, password included.
- ⚠️ Hardcoded JWT secret and API key in `config.js`; tokens never expire; the `.env` file exists but is never loaded.
- ⚠️ `DELETE /api/notes/:id` has no auth; `PUT` has auth but no ownership check; `/admin` routes have no auth at all.
- ⚠️ An API key shipped to the browser in `public/app.js`; notes rendered with `innerHTML` (XSS).
- ⚠️ Error responses leak stack traces; `/api/weather` has no error handling for the awaited request.
- 🤷 `body-parser` alongside Express 4.16+, which already ships `express.json()`.
- 🤷 `data/schema.sql` has drifted from the tables `server.js` creates.
- `.gitignore` does not exclude `.env` or `notes.db`.
