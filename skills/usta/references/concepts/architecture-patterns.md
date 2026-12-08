# Concept cards: architecture patterns

How a project is cut into parts and how those parts talk. Use a card's
**Signals** to search the project, then teach from what you find. If nothing
matches, say what you searched for (SKILL.md 5.3).

Card fields: **What** · **Signals** (files, folders, code patterns) ·
**Common mistakes** · **Alternatives** · **Related** (decisions-catalog IDs).

## Contents

1. Layered architecture
2. MVC
3. Feature folders (vertical slices)
4. Clean / hexagonal architecture
5. Monolith, modular monolith, services
6. Dependency injection
7. Middleware and request pipelines
8. Server/client boundary
9. Background jobs and events
10. Configuration as a layer

---

## 1. Layered architecture

- **What:** code grouped by technical job, each layer calling only the one below: presentation (routes, controllers, UI) → business logic (services) → data access (repositories, ORM) → database.
- **Signals:** folders `controller/ service/ repository/`, `routes/ services/ models/`, `components/ lib/`; imports that always point one way.
- **Common mistakes:** skipping layers in some files but not others; services that only forward calls; data-access code imported by UI components.
- **Alternatives:** feature folders (card 3); clean architecture (card 4); a flat structure for very small apps.
- **Related:** D02, D03.

## 2. MVC (Model-View-Controller)

- **What:** the model holds data and rules, the view renders, the controller receives input and picks the model and view. Server-side MVC renders HTML; in JSON APIs the "view" is the serialised response.
- **Signals:** `models/ views/ controllers/`; template engines (`ejs`, `pug`, Thymeleaf); Spring `@Controller` returning view names.
- **Common mistakes:** fat controllers holding all the logic; models that are only data with rules spread across controllers.
- **Alternatives:** layered API with a service layer; component-based UI (React) with a separate API.
- **Related:** D03.

## 3. Feature folders (vertical slices)

- **What:** everything for one feature lives together: UI, state, API calls, server code, tests.
- **Signals:** `features/<name>/`, `modules/<name>/`, Nest modules, Spring packages named by domain (`loan/`, `book/`).
- **Common mistakes:** features importing each other's internals; a `shared/` folder that grows into a second app.
- **Alternatives:** layers (card 1); a hybrid with layers inside each feature.
- **Related:** D02.

## 4. Clean / hexagonal architecture (ports and adapters)

- **What:** business rules in the centre, with no framework imports; the outside world (DB, HTTP, queues) plugs in through interfaces (ports) and implementations (adapters).
- **Signals:** `domain/ application/ infrastructure/` folders; interfaces like `TaskRepository` with an `adapters/` implementation; use-case classes.
- **Common mistakes:** applying it to a CRUD app (many files, little benefit); "domain" classes that still import ORM annotations.
- **Alternatives:** a plain service layer; feature folders.
- **Related:** D03.

## 5. Monolith, modular monolith, services

- **What:** one deployable unit; one unit with enforced module boundaries; several independently deployed services.
- **Signals:** one server entry point (monolith); module folders with public `index` files (modular); several apps in `docker-compose.yml`, `apps/` or `services/` with their own manifests.
- **Common mistakes:** splitting too early; services sharing one database; synchronous chains where one slow service blocks all.
- **Alternatives:** stay a monolith and extract a service only when a real constraint appears.
- **Related:** D01, D04.

## 6. Dependency injection (DI)

- **What:** a class receives what it needs (a repository, a clock, a client) instead of creating it. A container (Spring, Nest) builds and wires the objects.
- **Signals:** constructor parameters in `@Service`/`@Injectable` classes; `@Bean` methods; `providers:` in Nest modules; in plain JS, functions that take dependencies as arguments.
- **Common mistakes:** field injection hiding many dependencies; creating beans with `new`; injecting the current time instead of a `Clock`, which makes tests flaky.
- **Alternatives:** module-level singletons (`export const db = new PrismaClient()`), common and fine in small JS apps.
- **Related:** D05.

## 7. Middleware and request pipelines

- **What:** functions that run before (and sometimes after) the handler on every matching request: logging, parsing, auth, CORS, error handling.
- **Signals:** `app.use(...)` in Express; `src/middleware.ts` in Next.js; Spring `Filter`, `HandlerInterceptor`, `SecurityFilterChain`; Nest guards and interceptors.
- **Common mistakes:** order mistakes (auth after the route, body parser after the handler); middleware as the only auth check; an error handler registered before the routes.
- **Alternatives:** checks inside each handler (explicit but repetitive); decorators/annotations.
- **Related:** D21, D27.

## 8. Server/client boundary

- **What:** which code runs on the server and which ships to the browser. Anything in the browser bundle is public.
- **Signals:** `"use client"` / `"use server"`; `NEXT_PUBLIC_`/`VITE_` variables; imports of `@/lib/db` from client files; `fetch("/api/...")` as the only bridge.
- **Common mistakes:** secrets or DB clients imported into client components; `"use client"` high in the tree; trusting values the browser sends (prices, roles, user IDs).
- **Alternatives:** server components and server actions (less client code); a separate API with a thin client.
- **Related:** D04, D13, D28.

## 9. Background jobs and events

- **What:** work moved off the request path: queues, scheduled jobs, event listeners.
- **Signals:** `bullmq`, `agenda`, `node-cron`; Spring `@Scheduled`, `@Async`, `@EventListener`; Kafka/RabbitMQ clients.
- **Common mistakes:** long work done inside the request (timeouts); jobs that are not idempotent and run twice; `setTimeout` used as a job queue.
- **Alternatives:** keep it synchronous while it is fast; a managed queue or cron service.
- **Related:** D01.

## 10. Configuration as a layer

- **What:** one place that reads env variables and settings, validates them, and gives typed values to the rest of the code.
- **Signals:** `config.ts`/`env.ts` with a zod schema; `@ConfigurationProperties`; `application.yml` profiles.
- **Common mistakes:** `process.env.X` read in many files; defaults that hide a missing secret; config read at import time in tests.
- **Alternatives:** direct env reads (fine for 1-3 variables).
- **Related:** D28; see `concepts/config-env-deploy.md`.
