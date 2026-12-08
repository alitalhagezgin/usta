---
date: 2026-12-08
scope: uncommitted
base: 0351436
head: working tree
files_changed: 2
lines_changed: 19
level: intermediate
language: en
---

# Diff: a login gate in front of `/tasks`

## 1. Change summary

You added a Next.js **middleware** that redirects visitors without a session cookie to
`/login` before any `/tasks` page renders.

| File | Layer | Change (+/-) | What it does |
|---|---|---|---|
| [src/middleware.ts](../auth-middleware/src/middleware.ts) | Cross-cutting (runs before routing) | +16 / -0 (new) | No `taskly_session` cookie → redirect to `/login?from=<path>` |
| [.gitignore](../../tests/fixtures/nextjs-app/.gitignore) | Config | +3 / -0 | usta's own `.learn/` line, added during onboarding |

No env or secret files changed.

## 2. New concepts

| Concept | New to you? | One line | Where |
|---|---|---|---|
| Middleware | new | A function Next.js runs on the server **before** it picks a page or route; it can let the request through, redirect it, or rewrite it | [middleware.ts:4](../auth-middleware/src/middleware.ts#L4) |
| `config.matcher` | new | Tells Next.js which paths run the middleware; `/tasks/:path*` covers `/tasks` and everything under it | [middleware.ts:14-16](../auth-middleware/src/middleware.ts#L14-L16) |
| Optimistic vs. authoritative check | new | A cheap early check (is there a cookie?) in front of the real one (is the signature valid and unexpired?) | [middleware.ts:6](../auth-middleware/src/middleware.ts#L6) vs. [session.ts:40-44](../../tests/fixtures/nextjs-app/src/lib/session.ts#L40-L44) |
| `NextResponse.redirect` / `NextResponse.next()` | new | "Send the browser elsewhere" vs. "carry on to the page" | [middleware.ts:9](../auth-middleware/src/middleware.ts#L9), [middleware.ts:11](../auth-middleware/src/middleware.ts#L11) |

## 3. Architecture impact

Before, the page itself was the only gate. Now a request to `/tasks` passes two:

```
Browser ── GET /tasks/abc
   └─▶ middleware()                 src/middleware.ts:4
         │  no cookie? ──▶ 307 /login?from=/tasks/abc     src/middleware.ts:9
         │  cookie present (not verified)
         └─▶ TaskDetailPage         src/app/tasks/[id]/page.tsx:8
               └─▶ getSessionUserId()  checks HMAC + expiry   src/lib/session.ts:32
                     │  invalid? ──▶ redirect("/login")  (no `from`)   src/app/tasks/[id]/page.tsx:11
                     └─▶ db.task.findFirst({ id, ownerId })   src/app/tasks/[id]/page.tsx:15
```

`/api/*` is **not** matched, so API routes still answer with their own `401` JSON
([api/tasks/[id]/route.ts:11](../../tests/fixtures/nextjs-app/src/app/api/tasks/[id]/route.ts#L11)).

## 4. Decisions

| Decision | Label | Reasoning | Evidence |
|---|---|---|---|
| File named `src/middleware.ts`, exporting `middleware` and `config` | 🔒 Framework rule | Next.js only picks up middleware from this file name at the project (or `src/`) root | Next.js convention |
| Check only that the cookie **exists**, not that it is valid | ✅ Best practice (as long as pages keep their check) | Middleware runs on every matched request, so a cheap early exit is fine. The pages still run the real check: [tasks/page.tsx:6-9](../../tests/fixtures/nextjs-app/src/app/tasks/page.tsx#L6-L9), [tasks/[id]/page.tsx:9-12](../../tests/fixtures/nextjs-app/src/app/tasks/[id]/page.tsx#L9-L12). **Likely reason** for not reusing `getSessionUserId`: it reads cookies through `next/headers` and Node's `crypto` ([session.ts:1-2](../../tests/fixtures/nextjs-app/src/lib/session.ts#L1-L2)), and middleware runs in a different runtime with `request.cookies` instead | comment at [middleware.ts:3](../auth-middleware/src/middleware.ts#L3); likely reason |
| Match `/tasks/:path*` only, not `/api/*` | ✅ Best practice | A redirect to an HTML page would confuse `fetch` calls in [useTaskStore.ts](../../tests/fixtures/nextjs-app/src/store/useTaskStore.ts); a `401` is the right API answer | likely reason |
| Cookie name `"taskly_session"` typed again instead of shared | ⚠️ Problematic (low) | A second copy of [session.ts:4](../../tests/fixtures/nextjs-app/src/lib/session.ts#L4) | see Attention |
| Add `?from=<path>` to the login URL | ⚠️ Problematic (low) | Nothing reads it yet | see Attention |

## 5. Attention

| ⚠️ | Impact | Severity |
|---|---|---|
| **`from` is set but never used.** [middleware.ts:8](../auth-middleware/src/middleware.ts#L8) writes it; [LoginForm.tsx:27](../../tests/fixtures/nextjs-app/src/components/LoginForm.tsx#L27) always goes to `/tasks`. | A user who opened `/tasks/abc` lands on the list, not on that task. When you wire it up, accept only paths that start with a single `/`. Otherwise `/login?from=https://evil.example` becomes an **open redirect**. | low |
| **Cookie name duplicated.** [middleware.ts:5](../auth-middleware/src/middleware.ts#L5) hard-codes the value of `COOKIE_NAME` ([session.ts:4](../../tests/fixtures/nextjs-app/src/lib/session.ts#L4)), which is not exported. | Rename it in one file only, and every signed-in user gets sent to `/login` from `/tasks`. Nothing fails at build time. | low |
| **Two gates that could drift apart.** | If someone later deletes the page checks ("middleware handles it now"), a hand-made cookie such as `taskly_session=x` would reach the page with `userId` unset. Keep the page checks; they are the real lock. | low (today: none, both gates exist) |

Checked as well, and fine: no redirect loop (`/login` is outside the matcher), no secrets in
code, no new dependency. **Not changed by this diff:** the high-severity missing ownership
check in `DELETE` ([api/tasks/[id]/route.ts:37](../../tests/fixtures/nextjs-app/src/app/api/tasks/[id]/route.ts#L37)) is still
open. The middleware does not touch `/api`, so it cannot help there.

## 6. Learning suggestion

This is the topic of **lesson 06, Auth: the signed session cookie**. Lesson 02 is next for
you; `/usta` continues there. `/usta trace login` would also show this middleware in context.

**Check yourself:** someone opens DevTools, creates a cookie `taskly_session=hello` by
hand and visits `/tasks`. The middleware lets them through. Which line **does** stop them,
why does that line fail for `hello`, and where do they end up? Give `path:line`.
