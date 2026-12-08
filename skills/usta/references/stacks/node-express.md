# Stack: Node.js and Express

Covers Express apps and plain Node servers. Loaded when the scan reports
`express` or `node`. NestJS, Fastify and Koa are detection-only: reuse the Node
parts of this file and say that the framework details come from general
knowledge.

Express enforces almost no structure, so most folder choices are 🤷. Read the
`express` major version from `package.json`: Express 5 changed async error
handling.

## Contents

1. Folder structure: what is required (🔒) and what is chosen
2. Request lifecycle
3. Middleware order
4. Error handling (Express 4 vs 5)
5. Module systems and runtime
6. Common problems in generated projects
7. Official documentation

---

## 1. Folder structure

| Path or file | Role | Label |
|---|---|---|
| `package.json` | Dependencies, scripts, `"main"`, `"type"` | 🔒 |
| Entry file (`server.js`, `app.js`, `index.js`, `src/index.ts`) | Creates the app and calls `listen` | 🤷 name, 🔒 that one exists |
| `routes/` | Routers mounted with `app.use("/x", router)` | 🤷 |
| `controllers/`, `services/`, `models/` | Layering habit | 🤷 |
| `middleware/` | Auth, logging, validation middleware | 🤷 |
| `public/` | Static files, if `express.static("public")` is used | 🤷 (only the call makes it work) |
| `views/` | Templates, if a view engine is set | 🤷 |
| `.env` + `dotenv` | Local env variables | 🤷; never open the file |

Separating `app.js` (builds the app) from `server.js` (calls `listen`) is ✅:
tests can import the app without opening a port.

## 2. Request lifecycle

```
HTTP request → Node http server → Express app
  └─▶ app-level middleware in registration order (cors, express.json(), logging, session…)
        └─▶ router-level middleware (auth for /api/…)
              └─▶ route handler (req, res, next)
                    ├─ res.json / res.send / res.status → response ends
                    └─ next(err) or a thrown error → error middleware (err, req, res, next)
No matching route → falls through to a 404 handler (if one exists) or Express's default 404
```

Teaching points:
- Everything is a function `(req, res, next)`. The order of `app.use` and `app.get` calls is the pipeline.
- `req.body` is `undefined` unless a body parser (`express.json()`, `express.urlencoded()`) ran first.
- A handler must end the response or call `next()`; otherwise the request hangs.

## 3. Middleware order

| Order | Typical middleware | Why there |
|---|---|---|
| 1 | Security headers (`helmet`), CORS | Apply to everything, including errors |
| 2 | Body parsers, cookie parser | Handlers need parsed input |
| 3 | Logging, request IDs | See every request |
| 4 | Sessions / auth (global or per router) | Before protected routes |
| 5 | Routes | The actual work |
| 6 | 404 handler | Nothing matched |
| 7 | Error handler (4 arguments) | Must be registered last |

Mistakes to check: auth middleware registered after the routes it should protect;
an error handler registered before the routes; `cors()` with no options in front of
a cookie-based API.

## 4. Error handling (Express 4 vs 5)

| | Express 4 | Express 5 |
|---|---|---|
| Error thrown in a sync handler | Goes to error middleware | Same |
| Rejected promise in an `async` handler | **Not caught**: unhandled rejection, request hangs or process crashes | Passed to error middleware automatically |
| Common workaround | `try/catch` + `next(err)`, or an `asyncHandler` wrapper | Not needed |

An Express 4 app with `async` handlers and no wrapper or `try/catch` is ⚠️ medium
(correctness): one failing query can hang the request or crash the process.

## 5. Module systems and runtime

- `"type": "module"` in `package.json` → `.js` files are ES modules (`import`); otherwise CommonJS (`require`). `.mjs`/`.cjs` override it per file. This decides how files load: 🔒 Node rule. Which one to use is 🤷 (ESM is the modern default).
- `node --watch`, `nodemon` or `tsx watch` for development; plain `node` in production.
- TypeScript needs a build step (`tsc`) or a runner (`tsx`, `ts-node`); check `scripts`.
- `engines.node` in `package.json` states the supported Node version (✅ when present).

## 6. Common problems in generated projects

| Problem | Where to look | Label |
|---|---|---|
| SQL built by string concatenation or template literals | `db.query(`, `.all(`, `.run(` with `${` or `+` | ⚠️ high |
| Plaintext or fast-hashed passwords | signup/login handlers | ⚠️ high |
| Hardcoded session/JWT secret or fallback (`|| "secret"`) | `app.use(session(...))`, `jwt.sign` | ⚠️ high |
| Routes that change data with no auth or ownership check | `app.delete`, `app.put`, admin routes | ⚠️ high |
| Secret keys in files sent to the browser | `public/*.js`, templates | ⚠️ high |
| `cors()` with no options on a credentialed API | app setup | ⚠️ medium |
| Async handlers without error handling (Express 4) | route handlers | ⚠️ medium |
| No body size limit, no rate limit on login | `express.json()`, auth routes | ⚠️ low-medium |
| Error responses that send `err.message` or stack traces | error handler, `catch` blocks | ⚠️ medium |
| All routes in one file | entry file | 🤷 small app; maintainability note when large |
| `console.log` as the only logging | everywhere | 🤷 |
| `express.static` serving the project root | app setup | ⚠️ high (exposes source and `.env`) |

## 7. Official documentation

- Express: https://expressjs.com
- Express 5 migration guide: https://expressjs.com/en/guide/migrating-5.html
- Node.js API: https://nodejs.org/docs/latest/api/
- OWASP Cheat Sheet Series (Node.js security, SQL injection): https://cheatsheetseries.owasp.org
- helmet: https://helmetjs.github.io
- express-rate-limit: https://github.com/express-rate-limit/express-rate-limit
