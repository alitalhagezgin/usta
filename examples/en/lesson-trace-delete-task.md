---
lesson: 50
slug: trace-delete-task
title: "Trace: deleting a task"
mode: trace
level: intermediate
language: en
commit: 0351436
date: 2026-12-08
concepts: [optimistic-update, route-handler-dynamic-params, object-level-authorization]
---

# 50. Trace: deleting a task

## What is it?

Deleting a task is one click on the red **Delete** button. That click crosses every layer
of your project: a client component, the Zustand store, an HTTP `DELETE` request, a route
handler, the session check, Prisma, and finally SQLite. Following it shows how the layers
connect, and where one important check is missing.

## Where is it in your project?

1. **Trigger:** [TaskItem.tsx:22](../../tests/fixtures/nextjs-app/src/components/TaskItem.tsx#L22). The button calls `removeTask(task.id)`. Data: the task's `id` string.
2. **Client logic:** [TaskItem.tsx:9](../../tests/fixtures/nextjs-app/src/components/TaskItem.tsx#L9) picks `removeTask` from the store with a selector. [useTaskStore.ts:54](../../tests/fixtures/nextjs-app/src/store/useTaskStore.ts#L54) removes the task from `tasks` **before** the server is asked (optimistic update).
3. **Network call:** [useTaskStore.ts:55](../../tests/fixtures/nextjs-app/src/store/useTaskStore.ts#L55) sends `DELETE /api/tasks/<id>` with no body. The browser attaches the `taskly_session` cookie because the request is same-origin.
4. **Server entry:** [api/tasks/[id]/route.ts:30](../../tests/fixtures/nextjs-app/src/app/api/tasks/[id]/route.ts#L30). The folder `[id]` and the exported name `DELETE` decide that this function handles the request.
5. **Guard (login):** [route.ts:31](../../tests/fixtures/nextjs-app/src/app/api/tasks/[id]/route.ts#L31) calls `getSessionUserId()`, which checks the HMAC signature and expiry in [session.ts:40-44](../../tests/fixtures/nextjs-app/src/lib/session.ts#L40-L44). No valid cookie → `401` at [route.ts:33](../../tests/fixtures/nextjs-app/src/app/api/tasks/[id]/route.ts#L33).
6. **Guard (ownership):** ⚠️ none. `userId` is known at line 31 but never used again.
7. **Validation:** none. The `id` from [route.ts:36](../../tests/fixtures/nextjs-app/src/app/api/tasks/[id]/route.ts#L36) goes straight to Prisma. Prisma parameterises it, so this is not an injection risk.
8. **Business logic:** no service layer; the route calls Prisma directly.
9. **Data access:** [route.ts:37](../../tests/fixtures/nextjs-app/src/app/api/tasks/[id]/route.ts#L37) `db.task.delete({ where: { id } })` on the `Task` model ([schema.prisma:19](../../tests/fixtures/nextjs-app/prisma/schema.prisma#L19)). → external: SQLite.
10. **Response:** [route.ts:38](../../tests/fixtures/nextjs-app/src/app/api/tasks/[id]/route.ts#L38) `200 { ok: true }`.
11. **Back in the UI:** nothing reads the response. The list re-rendered at step 2 already, through [TaskList.tsx:9](../../tests/fixtures/nextjs-app/src/components/TaskList.tsx#L9) and [TaskList.tsx:25-27](../../tests/fixtures/nextjs-app/src/components/TaskList.tsx#L25-L27).

## How does it work?

```
[Delete button]                    TaskItem.tsx:22
   └─▶ removeTask(id)              useTaskStore.ts:53
         ├─ tasks.filter(...)      useTaskStore.ts:54   (UI updates now)
         └─▶ DELETE /api/tasks/:id (fetch, cookie)      useTaskStore.ts:55
               └─▶ DELETE handler  api/tasks/[id]/route.ts:30
                     ├─ getSessionUserId()  route.ts:31 → session.ts:32
                     └─▶ db.task.delete     route.ts:37   ⚠️ no owner check
                           └─▶ SQLite (Task)              → external
               ◀── 200 { ok: true }         route.ts:38   (ignored by the store)
```

The most important step is the handler:

[src/app/api/tasks/[id]/route.ts:30-39](../../tests/fixtures/nextjs-app/src/app/api/tasks/[id]/route.ts#L30-L39)

```ts
export async function DELETE(_request: Request, { params }: Params) {
  const userId = await getSessionUserId();
  if (!userId) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const { id } = await params;
  await db.task.delete({ where: { id } });
  return NextResponse.json({ ok: true });
}
```

- **Line 30:** `_request` starts with `_` because the body is never read; a `DELETE` here carries no data except the URL.
- **Line 31-34:** authentication. The handler answers "is *someone* logged in?".
- **Line 36:** in Next.js 15, `params` is a Promise (typed at [route.ts:6](../../tests/fixtures/nextjs-app/src/app/api/tasks/[id]/route.ts#L6)), so it is awaited.
- **Line 37:** the `where` holds only `id`. It never asks "does this task belong to `userId`?". That is authorization, and it is missing.

Compare the detail page, which does ask: [tasks/[id]/page.tsx:15](../../tests/fixtures/nextjs-app/src/app/tasks/[id]/page.tsx#L15) uses `findFirst({ where: { id, ownerId: userId } })`. So user B opening user A's task link gets a 404, but user B sending `DELETE` with the same id removes it.

## Why is it like this?

| Decision | Label | Reasoning | Evidence |
|---|---|---|---|
| Route at `api/tasks/[id]/route.ts`, function named `DELETE` | 🔒 Framework rule | The App Router maps the folder to the URL and the export name to the HTTP method; another name would never be called. | [route.ts:30](../../tests/fixtures/nextjs-app/src/app/api/tasks/[id]/route.ts#L30) |
| Login check before any DB call | ✅ Best practice | Rejects anonymous requests with `401` before touching data. | [route.ts:31-34](../../tests/fixtures/nextjs-app/src/app/api/tasks/[id]/route.ts#L31-L34) |
| `delete` filters by `id` only | ⚠️ Problematic (**high**) | Any logged-in user who has another user's task id can delete that task. Ids are not secret: they appear in every task link ([TaskItem.tsx:19](../../tests/fixtures/nextjs-app/src/components/TaskItem.tsx#L19)), so they end up in browser history and shared URLs. Likely reason: the other handlers got the owner filter and this one was missed. | likely reason |
| `db.task.delete` on a row that no longer exists | ⚠️ Problematic (low) | From Prisma's general behaviour (check the Prisma docs): `delete` throws when no row matches. Nothing catches it here, so a double click or two open tabs produce a `500` instead of a clean `404`. | likely reason |
| Remove from the list first, then call the API | 🤷 Arbitrary | Makes the click feel instant. A common pattern in tutorials; the toggle action uses the same idea and says so in a comment. | [useTaskStore.ts:44](../../tests/fixtures/nextjs-app/src/store/useTaskStore.ts#L44) |
| Response of `fetch` is ignored | ⚠️ Problematic (low) | If the server answers `401` or `500`, the task stays hidden until the next reload, then reappears. The user is told nothing. | [useTaskStore.ts:55](../../tests/fixtures/nextjs-app/src/store/useTaskStore.ts#L55) |

## What if it were different?

| Alternative | When it is better | What would change in this project | Cost |
|---|---|---|---|
| Keep it as is | Only if every user may manage every task. Your list, PATCH and detail page all filter by owner, so the app's own rule says no. | Nothing changes; the hole stays open. | Zero effort, high risk |
| `deleteMany({ where: { id, ownerId: userId } })` and return `404` when `count === 0` | The default fix. One query, owner check and delete in one step. | Only [route.ts:37](../../tests/fixtures/nextjs-app/src/app/api/tasks/[id]/route.ts#L37) changes, plus a 3-line `if`. It also removes the double-delete `500`, because `deleteMany` returns `count: 0` instead of throwing. Same shape as the PATCH handler above it. | Low: ~4 lines, one file |
| `findFirst` with the owner filter, then `delete` | When you need to tell "not found" from "not yours" (e.g. for audit logs), or run more checks first. | [route.ts:37](../../tests/fixtures/nextjs-app/src/app/api/tasks/[id]/route.ts#L37) becomes two queries, copying the pattern of [tasks/[id]/page.tsx:15](../../tests/fixtures/nextjs-app/src/app/tasks/[id]/page.tsx#L15). Two queries leave a small gap between check and delete. | Low, one extra query per delete |
| A shared helper in `src/lib`, e.g. `findOwnedTask(id, userId)` | When more task routes arrive and you want one place for the rule. | New file in [src/lib](../../tests/fixtures/nextjs-app/src/lib); the detail page, PATCH and DELETE call it. A missed check becomes harder, since there is one function to call. | Medium: 3 files |
| Client: `await` the fetch, restore the task if `!res.ok` | When honest feedback matters more than instant feel. | [useTaskStore.ts:53-56](../../tests/fixtures/nextjs-app/src/store/useTaskStore.ts#L53-L56) keeps a copy of the task, checks `res.ok`, puts it back and sets `error`. Note that `error` at [TaskList.tsx:16](../../tests/fixtures/nextjs-app/src/components/TaskList.tsx#L16) replaces the whole list, so you may want a separate message field. | Low to medium |

## Check yourself

The PATCH handler in the same file does **not** have this hole.
Which line in [route.ts](../../tests/fixtures/nextjs-app/src/app/api/tasks/[id]/route.ts) protects it, and which
HTTP status does a logged-in user get when they try to PATCH a task that belongs to
someone else? Give the line numbers.

## Go deeper

- [Next.js documentation](https://nextjs.org/docs) (App Router, Route Handlers)
- [Prisma documentation](https://www.prisma.io/docs) (CRUD: `delete` and `deleteMany`)
- [OWASP](https://owasp.org) (API Security Top 10: Broken Object Level Authorization)
