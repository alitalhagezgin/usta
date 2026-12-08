# Concept cards: config, env and deploy

How the project is configured, where secrets live, and how it gets built and
run. Never open `.env` files (including `.env.example`): learn variable names
from the code that reads them (`process.env.X`, `@Value("${x}")`).

Card fields: **What** · **Signals** · **Common mistakes** · **Alternatives** ·
**Related** (decisions-catalog IDs).

## Contents

1. Environment variables
2. `.env` files and examples
3. Config validation
4. Public vs server-only variables
5. Spring profiles and properties
6. Secrets management
7. Build and start scripts
8. Containers (Docker)
9. CI pipelines
10. Hosting targets and runtime limits
11. Logging, health checks and monitoring

---

## 1. Environment variables

- **What:** settings given to the process from outside the code (database URL, API keys, ports), so one build can run in many places.
- **Signals:** `process.env.X`, `import.meta.env.X`, `System.getenv`, `@Value("${x}")`, `os.environ`.
- **Common mistakes:** fallback values that hide a missing secret (`|| "dev-secret"`); the same variable read in many files with different defaults.
- **Alternatives:** a config module (card 3); config files for non-secret settings.
- **Related:** D28.

## 2. `.env` files and examples

- **What:** local files that set env variables for development. `.env.example` lists names for other developers. usta reports these files by name only.
- **Signals:** `.env`, `.env.local`, `.env.development`, `.env.example` at the root; `dotenv` in libraries; `.gitignore` lines for `.env*`.
- **Common mistakes:** a tracked `.env` (⚠️, secrets in git history); real values in `.env.example`; no example file, so setup is guesswork.
- **Alternatives:** a secrets manager; platform env settings.
- **Related:** D28.

## 3. Config validation

- **What:** checking at startup that every required setting exists and has the right type, and failing fast if not.
- **Signals:** `env.ts` with a zod schema, `@t3-oss/env-nextjs`, `@ConfigurationProperties` with `@Validated`, `envalid`.
- **Common mistakes:** validation that runs only when the variable is first used (fails at 3 a.m. instead of at deploy).
- **Alternatives:** direct reads for 1-3 variables.
- **Related:** D28.

## 4. Public vs server-only variables

- **What:** build tools inline some variables into the browser bundle: `NEXT_PUBLIC_*` (Next.js), `VITE_*` (Vite), `REACT_APP_*` (CRA). Those are public.
- **Signals:** those prefixes in code; `"server-only"` imports; env reads in `"use client"` files.
- **Common mistakes:** API secrets with a public prefix (high); server-only variables read in client code (they are `undefined` there, causing silent bugs).
- **Alternatives:** call a server route that holds the secret.
- **Related:** D28.

## 5. Spring profiles and properties

- **What:** `application.properties`/`.yml` holds settings; profiles (`application-dev.yml`, `application-prod.yml`) override them per environment, activated with `spring.profiles.active`.
- **Signals:** `src/main/resources/application*.{properties,yml}`, `@Profile`, `@ConfigurationProperties`, `${ENV_VAR:default}` placeholders.
- **Common mistakes:** real passwords in committed properties; `ddl-auto=update` or H2 console enabled in prod profiles; defaults in placeholders that hide missing secrets.
- **Alternatives:** env variables only; a config server for many services.
- **Related:** D09, D28.

## 6. Secrets management

- **What:** keeping keys, passwords and tokens out of code and git, and rotating them.
- **Signals:** hosting dashboard env settings, Vault, AWS/GCP secret managers, GitHub Actions `secrets.*`, Doppler.
- **Common mistakes:** secrets in code, client bundles or logs; one shared secret for dev and prod; no rotation after a leak.
- **Alternatives:** platform env settings (enough for most small apps).
- **Related:** D28.

## 7. Build and start scripts

- **What:** the commands that turn source into something runnable: `npm run build`, `mvn package`, `next start`, `java -jar`.
- **Signals:** `scripts` in `package.json`, `pom.xml` plugins, `build.gradle` tasks, `Makefile`, `Procfile`.
- **Common mistakes:** `dev` mode used in production; build steps that need secrets at build time; migrations run on every start without locking.
- **Alternatives:** n/a: teach what each script does and when it runs.
- **Related:** D09.

## 8. Containers (Docker)

- **What:** packaging the app with its runtime into an image that runs the same everywhere.
- **Signals:** `Dockerfile`, `docker-compose.yml`, `.dockerignore`.
- **Common mistakes:** `COPY . .` without `.dockerignore` (copies `.env` and `node_modules` into the image); running as root; a single stage with dev dependencies; secrets in `ENV` lines.
- **Alternatives:** platform buildpacks; serverless deploys without containers.
- **Related:** D28.

## 9. CI pipelines

- **What:** automated checks on each push or pull request: install, lint, test, build, sometimes deploy.
- **Signals:** `.github/workflows/*.yml`, `.gitlab-ci.yml`, `Jenkinsfile`.
- **Common mistakes:** no CI; CI that never runs tests; secrets printed in logs; deploy without passing tests.
- **Alternatives:** pre-commit hooks for fast local checks (not a replacement).
- **Related:** D30.

## 10. Hosting targets and runtime limits

- **What:** where the app runs: serverless functions, edge runtimes, containers, a VM. Each has limits (execution time, file system, Node APIs).
- **Signals:** `vercel.json`, `netlify.toml`, `fly.toml`, `render.yaml`, `export const runtime = "edge"`, Kubernetes manifests.
- **Common mistakes:** SQLite or local file uploads on ephemeral or serverless disks; Node-only APIs (`crypto`, `fs`) in edge code; long jobs in functions with time limits.
- **Alternatives:** a managed database and object storage; a container host for long-running work.
- **Related:** D08.

## 11. Logging, health checks and monitoring

- **What:** logs explain what happened, health checks tell the platform the app is alive, monitoring alerts you when it is not.
- **Signals:** pino/winston/SLF4J, `/health` or `/actuator/health`, Sentry, OpenTelemetry.
- **Common mistakes:** logging secrets or personal data; `/actuator` endpoints exposed publicly; no error reporting at all.
- **Alternatives:** platform logs only (fine at the start).
- **Related:** D29.
