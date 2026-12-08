# Analysis playbook

How usta reads a project: discovery steps, the manual fallback, recognising
architecture, finding entry points, mining git history, focusing in large repos.

## Contents

1. Discovery steps
2. Manual scan (when the scripts cannot run)
3. Entry points by stack
4. Layers: folder names and their usual role
5. Architecture pattern signals
6. Mining git history for decisions
7. Large repositories
8. Refreshing the map when HEAD moves
9. Verifying references

---

## 1. Discovery steps

1. Run `scan_project.py` (SKILL.md 3). Read its JSON: `stacks`, `libraries`,
   `entry_points`, `notable_files`, `config_files`, `test_dirs`, `size`, `tree`.
2. Read the README (first ~150 lines) and the manifests (`package.json`,
   `pom.xml`, `build.gradle*`, `pyproject.toml`).
3. Read every entry point and the files in `notable_files`, except env files.
4. Run `import_graph.py` when the project has more than ~30 source files, or
   when you need layers or a trace. Its `hubs` are the files most of the project
   depends on: good teaching anchors.
5. `git log --oneline -n 50` (section 6).
6. Classify layers (section 4) and the overall pattern (section 5).
7. Note decisions as you go, each with a label and evidence (pedagogy.md 4).
8. Write `.learn/project-map.md` from `templates/project-map.md`.

Never open env files (including `.env.example`, which sometimes holds real
values) or other secret files. Learn variable names from the code that reads
them: `process.env.SESSION_SECRET`, `@Value("${library.loan-days}")`,
`${DATABASE_PASSWORD}` in `docker-compose.yml`, `os.environ["KEY"]`.

## 2. Manual scan (when the scripts cannot run)

Reproduce the scanner with tools. Skip `node_modules`, `.git`, `dist`, `build`,
`target`, `.next`, `venv`, `.venv`, `__pycache__`, `.learn` in every pattern.

| Goal | How |
|---|---|
| Manifests and stack | Glob `package.json`, `*/package.json`, `pom.xml`, `build.gradle*`, `requirements*.txt`, `pyproject.toml`; Read them. Use the rules in section 3. |
| Tree | Glob `*` and `*/*` at the root, then `src/**` style globs for the main folders. Summarise; do not list thousands of files. |
| Entry points | Glob the candidates in section 3. Java: Grep `@SpringBootApplication`. |
| Notable files | Glob `**/schema.prisma`, `**/middleware.*`, `**/Dockerfile`, `**/docker-compose*.yml`, `**/migration*/**`, `.github/workflows/*`; Grep -l `auth|session|security` in source file names. |
| Env files | Glob `**/.env*` to learn names only. Never Read them. |
| Tests | Glob `**/{test,tests,__tests__,spec}/` and `**/*.{test,spec}.*`. |
| Imports | Grep `^import |require\(` within the folder you are teaching, not the whole repo. |

Write `scanner: manual` in the map, and keep the tree to the top three levels.

## 3. Entry points by stack

| Stack | Where requests or execution start |
|---|---|
| Next.js App Router | `app/layout.tsx` (root shell), `app/**/page.tsx` (pages), `app/**/route.ts` (API), `middleware.ts` (runs before matching routes); optionally under `src/` |
| Next.js Pages Router | `pages/_app.tsx`, `pages/**/*.tsx`, `pages/api/**` |
| React + Vite | `index.html` → `src/main.tsx` → `src/App.tsx` |
| React (CRA) | `public/index.html` → `src/index.js` → `src/App.js` |
| Express / Node | `package.json` `main` or the file in `scripts.start` (`server.js`, `app.js`, `src/index.ts`); the `app.listen` call; `app.use(...)` order defines middleware |
| NestJS | `src/main.ts` (`NestFactory.create`) → `app.module.ts` |
| Spring Boot | The class with `@SpringBootApplication`; `@RestController` classes are HTTP entry points; `application.yml` / `.properties` |
| Django (detection only) | `manage.py`, `*/settings.py`, `*/urls.py` |
| FastAPI / Flask (detection only) | The file creating `FastAPI()` / `Flask(__name__)` |

## 4. Layers: folder names and their usual role

| Folder names | Usual layer | Check by reading |
|---|---|---|
| `app/`, `pages/`, `routes/`, `controller(s)/`, `api/` | HTTP / routing | Exports handlers, has route annotations or `router.get` |
| `components/`, `ui/`, `views/` | UI | Returns JSX/templates |
| `service(s)/`, `use-cases/`, `domain/` | Business logic | Called by routes; holds rules |
| `repository/`, `repositories/`, `dao/`, `db/`, `lib/db.*`, `prisma/` | Data access | Talks to the database |
| `model(s)/`, `entity/`, `entities/`, `schema*` | Data shape | Classes/schemas mapped to tables |
| `dto/`, `types/`, `schemas/`, `validation*` | Contracts | Request/response shapes, validation |
| `store/`, `state/`, `context/`, `hooks/` | Client state | Stores, providers, custom hooks |
| `middleware*`, `config/`, `lib/`, `utils/` | Cross-cutting | Auth checks, CORS, helpers |

Names are hints. Confirm the role by reading one file per folder.

## 5. Architecture pattern signals

| Pattern | Signals | Typical teaching point |
|---|---|---|
| Layered (controller → service → repository) | Folders per technical layer; imports flow one way | Clear boundaries; features spread over many folders |
| Feature-based (vertical slices) | Folders per domain (`tasks/`, `billing/`) each holding route + logic + data | Cohesion; watch for shared code duplication |
| Full-stack framework (Next.js) | UI and API in one `app/` tree; server components query the DB directly | Where the client/server boundary is (`"use client"`) |
| MVC | `models/`, `views/`, `controllers/` | Classic split; logic often leaks into controllers |
| Everything in one file | One large `server.js`/`app.py` with routes, SQL and config | Works small, hard to test and grow; good first refactor lesson |
| Monorepo | `apps/`, `packages/`, workspace config | Which package depends on which |
| Separate front and back | `frontend/` + `backend/` or two manifests | The HTTP contract between them |

Use `import_graph.py` edges to confirm direction: in a healthy layered app,
repositories do not import controllers. Report cycles or backward edges as
teaching points, labelled per pedagogy.md 4.

## 6. Mining git history for decisions

Commit messages are the best evidence for *why*.

| Question | Command |
|---|---|
| Recent story of the project | `git log --oneline -n 50` |
| When and why a file appeared | `git log --diff-filter=A --format="%h %ad %s" --date=short -- <path>` |
| History of one file | `git log --format="%h %ad %s" --date=short -n 20 -- <path>` |
| When a library or symbol arrived | `git log -S "<string>" --format="%h %ad %s" --date=short` |
| What one commit changed | `git show --stat <hash>` |

Rules:
- A message counts as evidence only if it states a reason ("switch to SQLite so
  the demo runs without Docker"). "update", "fix", "wip" are not evidence.
- Quote the message and give the short hash: `a1b2c3d` "switch to SQLite so…".
- A whole project in one or two commits ("initial commit") means there is no
  history to mine; say that the reasons are "likely reasons".
- Never run commands that change the repository.

## 7. Large repositories

Thresholds: more than ~500 source files, more than ~50k LOC, or a monorepo.

1. Tell the user the size, list the main areas (top-level folders or workspace
   packages), and ask which one to focus on. Record the focus in the map.
2. Run `import_graph.py` and teach from `hubs` outward.
3. Read files in parts (Read with offset/limit). Never read whole folders.
4. Keep the curriculum to the focused area; list the rest under "Not covered".
5. Grep within the focus folder, not the whole repo.

## 8. Refreshing the map when HEAD moves

1. Compare the map's `commit` with `git rev-parse --short HEAD`.
2. Run `git diff --stat <map commit> HEAD` (and `git status --short` for
   uncommitted work).
3. Update only the affected sections: new or removed files in Structure, new
   dependencies in Stack, new routes in Entry points, new decisions.
4. Set `commit` and `scanned_at`. If more than ~30% of files changed, or the
   map commit no longer exists, rescan from scratch.
5. Mention in one line what changed since last time, and suggest `/usta diff`
   if the change looks worth a lesson.

## 9. Verifying references

Before any `path:line` goes into a lesson or a diff explanation:

1. The file exists (Glob) and you read it in this session.
2. The line you cite contains what you say. Re-read a small window around it if
   the file may have changed.
3. Ranges (`#L12-L20`) match the excerpt exactly.
4. The relative link from `.learn/lessons/` or `.learn/diffs/` is `../../` +
   the path from the project root; from `.learn/` it is `../` + the path.
5. If a reference cannot be verified, remove the claim.
