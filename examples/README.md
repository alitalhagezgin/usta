**English** | [Türkçe](tr/README.md)

# Examples

Real usta output, produced from the [`nextjs-app`](../tests/fixtures/nextjs-app/)
test fixture (a small Next.js 15 task board with Prisma, Zustand and a signed
session cookie). The profile was intermediate level, after lesson 01 of the
tour. Each example exists in English and Turkish.

| Example | Command | English | Türkçe |
|---|---|---|---|
| A trace lesson | `/usta trace delete task` | [en/lesson-trace-delete-task.md](en/lesson-trace-delete-task.md) | [tr/lesson-trace-delete-task.md](tr/lesson-trace-delete-task.md) |
| A live-mode explanation | `/usta diff` | [en/diff-auth-middleware.md](en/diff-auth-middleware.md) | [tr/diff-auth-middleware.md](tr/diff-auth-middleware.md) |

**The diff example** explains an uncommitted change that adds
[`auth-middleware/src/middleware.ts`](auth-middleware/src/middleware.ts) to the
fixture: a Next.js middleware that redirects signed-out visitors to `/login`.
The fixture itself has no middleware, so the file is kept here.

**What was edited:** nothing in the text. usta writes links relative to
`.learn/lessons/` or `.learn/diffs/` in the user's project; here they were
rewritten to point into `tests/fixtures/nextjs-app/` so they work on GitHub.
Line anchors are unchanged.

The English and Turkish files are separate runs, not translations, so their
wording and some details differ while the structure is the same.
