# Stack: React and Next.js

Covers Next.js (App Router and Pages Router) and plain React apps built with
Vite or Create React App. Loaded when the scan reports `nextjs`, `react`,
`react-vite` or `react-cra`.

Versions matter here: read the `next` and `react` versions from `package.json`
and say which version a rule applies to. When unsure, link the official docs.

## Contents

1. Folder structure: what is required (🔒) and what is chosen
2. Request lifecycle (App Router)
3. Server and client components
4. Pages Router differences
5. Vite and Create React App
6. Common problems in generated projects
7. Official documentation

---

## 1. Folder structure

**Next.js App Router** (`app/` or `src/app/`):

| Path or file | Role | Label |
|---|---|---|
| `app/**/page.tsx` | A page; the folder path is the URL | 🔒 |
| `app/**/layout.tsx` | Wraps pages below it; root layout needs `<html>` and `<body>` | 🔒 |
| `app/**/route.ts` | API endpoint; exports `GET`, `POST`, `PATCH`, `DELETE`… | 🔒 |
| `loading.tsx`, `error.tsx`, `not-found.tsx` | Loading UI, error boundary (must be a client component), 404 | 🔒 |
| `[id]/`, `[...slug]/` | Dynamic segments; value arrives in `params` | 🔒 |
| `(group)/` | Groups routes without changing the URL | 🔒 |
| `_folder/` | Private folder, never a route | 🔒 |
| `middleware.ts` (root or `src/`) | Runs before matching routes; Next.js 16 renames it `proxy.ts` (check the version) | 🔒 |
| `public/` | Static files served from `/` | 🔒 |
| `next.config.{js,mjs,ts}` | Framework config | 🔒 |
| `components/`, `lib/`, `store/`, `hooks/`, `types/` | Common habits, nothing enforces them | 🤷 |
| `@/*` path alias in `tsconfig.json` | Default in `create-next-app`; convenient | ✅ |

## 2. Request lifecycle (App Router)

```
Browser request
  └─▶ middleware.ts / proxy.ts (if the path matches `config.matcher`)
        └─▶ router picks the route segment
              ├─ page: layouts → page (server components run on the server)
              │        → HTML + RSC payload streamed → client components hydrate
              └─ route.ts: GET/POST/... handler → Response / NextResponse.json
Client navigation (<Link>): fetches the RSC payload, not a full page
Mutations: fetch to route.ts, or a server action ("use server") → revalidatePath / router.refresh
```

Teaching points:
- Server components can read the database directly (`await db.task.findMany()` in a page). That is a deliberate shortcut, not a bug, but it skips any API-level checks, so ownership checks must be in the page too.
- In Next.js 15+, `params` and `searchParams` are Promises (`const { id } = await params`). `cookies()` and `headers()` are async too.
- Caching defaults changed between 14 and 15 (15 caches less by default). Read the version before teaching caching.

## 3. Server and client components

| | Server component (default) | Client component (`"use client"`) |
|---|---|---|
| Runs | On the server only | Server for first HTML, then in the browser |
| Can use | `async`/`await`, DB, secrets, `fs` | `useState`, `useEffect`, event handlers, browser APIs |
| Ships JS to browser | No | Yes, plus everything it imports |

- `"use client"` marks a boundary: everything imported below it becomes client code.
- Server-only modules can import `server-only` to make a client import fail at build time.
- `"use server"` marks server actions: callable from the client, so they are public endpoints.

## 4. Pages Router differences

Signals: `pages/` folder, `_app.tsx`, `_document.tsx`, `pages/api/*.ts`.

| Topic | Pages Router |
|---|---|
| Routing | `pages/tasks/[id].tsx` → `/tasks/:id` (🔒) |
| Data fetching | `getServerSideProps`, `getStaticProps`, `getStaticPaths` |
| API | `pages/api/*.ts` exporting `handler(req, res)` |
| Layout | `_app.tsx` wraps every page |

Both routers can live in one project during migration; say so if you see both.

## 5. Vite and Create React App

**Vite** (`vite.config.*`, `index.html` at the root, `src/main.tsx`):
- `index.html` at the root and the `src/main.tsx` entry are 🔒 conventions (configurable, rarely changed).
- Only `VITE_*` variables reach the client, via `import.meta.env`. They are public.
- Routing is a library choice (React Router, TanStack Router): 🤷 unless the project needs it.
- No server: data comes from an external API or BaaS. Ask where secrets live.

**Create React App** (`react-scripts` in dependencies):
- `public/index.html` and `src/index.{js,tsx}` are 🔒.
- Only `REACT_APP_*` variables reach the client.
- CRA is deprecated by the React team (2025). Keeping it is 🤷 for a small app; note the migration path (Vite or a framework) as an alternative, not as ⚠️.

## 6. Common problems in generated projects

| Problem | Where to look | Label |
|---|---|---|
| Route handler or server action with no session check | `route.ts`, `"use server"` files | ⚠️ high |
| Session check but no ownership check (`where: { id }` only) | `[id]/route.ts`, `[id]/page.tsx` | ⚠️ high |
| Middleware checks cookie presence and handlers trust it | `middleware.ts` + handlers | ⚠️ high if handlers skip verification |
| Secrets in `NEXT_PUBLIC_*` / `VITE_*` | env reads in code | ⚠️ high |
| `"use client"` in a layout or high-level page | `layout.tsx`, `page.tsx` first line | ⚠️ low-medium (bundle size) |
| `fetch` without `res.ok` check; optimistic update without rollback | `store/`, hooks | ⚠️ medium |
| `new PrismaClient()` per file or per request | `lib/db.ts`, handlers | ⚠️ medium |
| `prisma db push` and no migrations | `package.json` scripts | 🤷 prototype, ⚠️ with real data |
| `findMany()` with no `take` | handlers, pages | ⚠️ low (grows with data) |
| `dangerouslySetInnerHTML` with user data | components | ⚠️ high (XSS) |
| `useEffect` setting state from props or other state | components | 🤷 / maintainability |
| Hand-written client types that drift from the schema | `types/` | 🤷 |

## 7. Official documentation

- Next.js: https://nextjs.org/docs
- React: https://react.dev
- Vite: https://vite.dev/guide/
- Prisma: https://www.prisma.io/docs
- zod: https://zod.dev
- Zustand: https://github.com/pmndrs/zustand
- TanStack Query: https://tanstack.com/query/latest
- Auth.js: https://authjs.dev
