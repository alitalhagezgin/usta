# Concept cards: API design

How the server exposes operations to clients: shapes, status codes, errors and
contracts.

Card fields: **What** · **Signals** · **Common mistakes** · **Alternatives** ·
**Related** (decisions-catalog IDs).

## Contents

1. REST resources and HTTP methods
2. Status codes
3. Request validation
4. Error format
5. Pagination, filtering, sorting
6. Idempotency
7. DTOs and response shapes
8. Versioning and contracts
9. GraphQL
10. RPC styles: tRPC and server actions

---

## 1. REST resources and HTTP methods

- **What:** URLs name resources (`/tasks`, `/tasks/42`); methods say what to do: `GET` read, `POST` create, `PUT` replace, `PATCH` change part, `DELETE` remove.
- **Signals:** `export async function GET/POST/PATCH/DELETE` in `route.ts`; `app.get/post`; `@GetMapping`, `@PostMapping`.
- **Common mistakes:** verbs in URLs (`/deleteTask`); state changes on `GET`; `POST` for everything.
- **Alternatives:** RPC style (card 10); GraphQL (card 9).
- **Related:** D19.

## 2. Status codes

- **What:** the number that tells clients what happened. 200 OK, 201 Created, 204 No Content, 400 bad input, 401 not signed in, 403 signed in but not allowed, 404 not found, 409 conflict, 422 validation failed (some APIs), 500 server bug.
- **Signals:** `NextResponse.json(x, { status })`, `res.status(...)`, `ResponseEntity.status(...)`, `@ResponseStatus`.
- **Common mistakes:** 200 with `{ error }` in the body; 500 for user mistakes; 401 vs 403 mixed up; 404 vs 403 inconsistency revealing records.
- **Alternatives:** n/a: consistency is the goal.
- **Related:** D21.

## 3. Request validation

- **What:** checking shape, types and limits of input on the server before using it.
- **Signals:** `z.object(...).safeParse`, Joi/Yup schemas, `@Valid` plus `@NotBlank`/`@Size`, `class-validator`.
- **Common mistakes:** client-only checks; validating but then using `req.body`; no length limits; `@Valid` missing on nested objects.
- **Alternatives:** shared schemas used on client and server; generated validators from OpenAPI.
- **Related:** D20.

## 4. Error format

- **What:** one consistent body for errors, for example `{ "error": "message" }` or RFC 9457 problem details (`type`, `title`, `status`, `detail`).
- **Signals:** `@RestControllerAdvice`, `ProblemDetail`, Express error middleware, a shared `errorResponse()` helper.
- **Common mistakes:** stack traces or SQL in responses; a different shape per route; validation errors without field names.
- **Alternatives:** problem details (standard) vs a small custom shape (fine if consistent).
- **Related:** D21.

## 5. Pagination, filtering, sorting

- **What:** returning lists in pages, with filters and an order, so responses stay small.
- **Signals:** `take`/`skip`, `cursor`, `Pageable`, `?page=&size=`, `LIMIT/OFFSET`.
- **Common mistakes:** no limit; sort field taken from the URL straight into SQL; offset pagination on huge or fast-changing tables.
- **Alternatives:** cursor pagination; infinite scroll on top of cursors.
- **Related:** D23.

## 6. Idempotency

- **What:** repeating a request has the same effect as sending it once. `GET`, `PUT`, `DELETE` should be idempotent; `POST` usually is not.
- **Signals:** `Idempotency-Key` headers; upserts; unique constraints guarding duplicates.
- **Common mistakes:** double-clicked "Pay" or "Create" making two records; retries creating duplicates.
- **Alternatives:** disable the button while pending (UX only); idempotency keys; unique constraints.
- **Related:** D12, D17.

## 7. DTOs and response shapes

- **What:** explicit request and response types instead of raw entities.
- **Signals:** `*Request`/`*Response` records, `select:` in Prisma, mapper functions, `src/types/`.
- **Common mistakes:** leaking internal or private fields; client types that drift from server responses; dates typed as `Date` on the client although JSON sends strings.
- **Alternatives:** generated types (OpenAPI, tRPC inference).
- **Related:** D22.

## 8. Versioning and contracts

- **What:** keeping old clients working while the API changes: `/v1/` paths, headers, or additive-only changes; a written contract (OpenAPI).
- **Signals:** `/api/v1/`, `openapi.yaml`, springdoc, `swagger`.
- **Common mistakes:** renaming fields that a mobile app still uses; no contract, so clients guess.
- **Alternatives:** for a single web client in the same repo, no versioning is fine.
- **Related:** D19.

## 9. GraphQL

- **What:** one endpoint; clients ask for exactly the fields they need from a typed schema.
- **Signals:** `schema.graphql`, `typeDefs`, resolvers, `@apollo/`, `graphql-yoga`, Spring for GraphQL.
- **Common mistakes:** N+1 in resolvers (use DataLoader); no depth or cost limits; auth checks only at the top level.
- **Alternatives:** REST; tRPC.
- **Related:** D19.

## 10. RPC styles: tRPC and server actions

- **What:** calling server functions from the client with types shared end to end. Server actions are Next.js functions marked `"use server"` and called from forms or code.
- **Signals:** `@trpc/server`, `createTRPCRouter`, `"use server"`, `action={createTask}`.
- **Common mistakes:** forgetting that a server action is a public HTTP endpoint (needs auth and validation, high if missing); huge procedures mixing many concerns.
- **Alternatives:** REST route handlers when non-TypeScript clients exist.
- **Related:** D19.
