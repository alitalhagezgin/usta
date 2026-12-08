# Taskly

A small task board built with Next.js, Prisma and SQLite.

## Getting started

```bash
cp .env.example .env
npm install
npm run db:push
npm run db:seed
npm run dev
```

Open http://localhost:3000 and log in with `demo@example.com` / `demo-password`.

## Notes

- We picked SQLite so the app runs without a database server. Switch the
  Prisma provider to `postgresql` before deploying.
- Sessions are signed cookies (HMAC) instead of a third-party auth library,
  to keep the dependency list short.
