# Concept cards: auth

Authentication (who are you?), authorization (what may you do?) and the
browser security rules around them. Findings here are often ⚠️: give impact and
severity (pedagogy.md 4). Never print a secret value you find; name the file
and line and write `"<redacted>"`.

Card fields: **What** · **Signals** · **Common mistakes** · **Alternatives** ·
**Related** (decisions-catalog IDs).

## Contents

1. Authentication vs authorization
2. Password storage
3. Sessions in cookies
4. JWT
5. Cookie flags and CSRF
6. Route guards and middleware
7. Ownership checks (IDOR)
8. Roles and permissions
9. OAuth / OpenID Connect and hosted auth
10. CORS
11. Rate limiting and brute force

---

## 1. Authentication vs authorization

- **What:** authentication proves identity (login). Authorization decides what that identity may do (this task, this admin page).
- **Signals:** login handlers and session helpers (authentication); `ownerId`/`userId` filters, role checks, `@PreAuthorize` (authorization).
- **Common mistakes:** "signed in" treated as "allowed" (card 7); authorization checked in the UI only (hidden buttons).
- **Alternatives:** n/a: every app with users needs both.
- **Related:** D25, D27.

## 2. Password storage

- **What:** store a slow, salted hash (argon2id, bcrypt, scrypt), never the password.
- **Signals:** `bcrypt.hash`/`compare`, `argon2`, `PasswordEncoder`, `BCryptPasswordEncoder`; a `password` column compared with `===` or in SQL.
- **Common mistakes:** plaintext (high); MD5/SHA-256 (fast, high); comparing in SQL (`WHERE password = ?`); login errors that reveal whether the email exists.
- **Alternatives:** a hosted provider so the app never stores passwords.
- **Related:** D26.

## 3. Sessions in cookies

- **What:** after login the server sets a cookie. Either it holds a random session ID that maps to server-side data, or it holds signed data (user ID plus expiry plus HMAC signature).
- **Signals:** `cookies().set`, `res.cookie`, `express-session`, `HttpSession`, `createHmac`, `timingSafeEqual`.
- **Common mistakes:** unsigned cookies holding a user ID; expiry stored but never checked; a hardcoded signing secret; signature compared with `===`.
- **Alternatives:** server sessions in a store (revocable); JWT (card 4); a library (Auth.js, iron-session, Spring Session).
- **Related:** D24.

## 4. JWT (JSON Web Token)

- **What:** a signed token holding claims (user ID, expiry). Anyone can read it; only the signer can create a valid one.
- **Signals:** `jsonwebtoken`, `jose`, `jwt.sign`/`verify`, `Authorization: Bearer`, Spring `oauth2ResourceServer().jwt()`.
- **Common mistakes:** `jwt.decode` used instead of `verify`; no `exp`; secrets in the token payload; token in `localStorage`; no way to revoke.
- **Alternatives:** cookie sessions for browser apps; short-lived JWT plus refresh token for APIs.
- **Related:** D24.

## 5. Cookie flags and CSRF

- **What:** `HttpOnly` (JavaScript cannot read it), `Secure` (HTTPS only), `SameSite` (`Lax`/`Strict` limit cross-site sending). CSRF is a forged cross-site request that rides on the user's cookie.
- **Signals:** cookie options objects; `csurf` or CSRF tokens; Spring `csrf()` config; `SameSite` settings.
- **Common mistakes:** session cookies without `HttpOnly`; `SameSite=None` without need; state-changing `GET` routes; Spring CSRF disabled on a cookie-session app.
- **Alternatives:** `SameSite=Lax` plus non-GET mutations covers most cases; CSRF tokens for older browsers or `SameSite=None`.
- **Related:** D24.

## 6. Route guards and middleware

- **What:** code that blocks unauthenticated requests before the handler runs.
- **Signals:** Next.js `src/middleware.ts` with a `matcher`; Express `app.use(requireAuth)` or per-route middleware; Spring `SecurityFilterChain` with `authorizeHttpRequests`; Nest guards.
- **Common mistakes:** guards that check only that a cookie exists (fine as a quick check if handlers verify it, ⚠️ if they do not); routes added later outside the matcher; middleware as the only gate.
- **Alternatives:** checks inside each handler; both (quick check in middleware, real check near the data).
- **Related:** D27.

## 7. Ownership checks (IDOR)

- **What:** confirming that the signed-in user may touch *this* record. Missing it is an IDOR (insecure direct object reference): change the ID in the URL, get someone else's data.
- **Signals:** handlers that take `params.id` / `@PathVariable id`; queries with `{ id }` only (risk) vs `{ id, ownerId: userId }` (safe); `deleteById(id)` with no prior check.
- **Common mistakes:** checked on read but not on update or delete; checked in the UI only; returning 403 vs 404 inconsistently (403 confirms the record exists).
- **Alternatives:** filter by owner in every query; a policy function; row-level security in the database.
- **Related:** D27. A missing ownership check on user data is ⚠️ high.

## 8. Roles and permissions

- **What:** role-based access control (RBAC): users have roles, roles allow actions.
- **Signals:** `role` columns, `isAdmin`, `hasRole`, `@PreAuthorize("hasRole('ADMIN')")`, `/admin` routes.
- **Common mistakes:** role read from a client-supplied value; admin routes with no role check; role checks scattered in many handlers.
- **Alternatives:** permission-based checks; attribute-based rules for complex cases.
- **Related:** D27.

## 9. OAuth / OpenID Connect and hosted auth

- **What:** login delegated to a provider (Google, GitHub, Auth0, Clerk). OAuth grants access; OpenID Connect adds identity.
- **Signals:** `next-auth`/`@auth/`, `passport-google-oauth20`, `spring-boot-starter-oauth2-client`, `@clerk/`, callback routes like `/api/auth/callback`.
- **Common mistakes:** client secrets in client code; unvalidated `redirect_uri`/callback URLs; trusting the provider's email without `email_verified`.
- **Alternatives:** email/password with a library; magic links.
- **Related:** D25.

## 10. CORS (Cross-Origin Resource Sharing)

- **What:** browser rules that decide which other origins may read your API's responses. CORS is not authentication: it does not stop curl or servers.
- **Signals:** `cors()` in Express, `@CrossOrigin`, `CorsConfigurationSource`, `allowedOrigins`, `Access-Control-Allow-Origin` headers.
- **Common mistakes:** `*` on an API that uses cookies or tokens; reflecting any `Origin`; treating CORS as access control.
- **Alternatives:** same-origin setup (frontend and API on one domain) needs no CORS; an explicit allow-list.
- **Related:** D27.

## 11. Rate limiting and brute force

- **What:** limiting how often a client may try login, signup, password reset or expensive endpoints.
- **Signals:** `express-rate-limit`, middleware with counters, Bucket4j, gateway or platform rules.
- **Common mistakes:** none on login (password guessing, medium); limits per server instance only; limits keyed on a spoofable header.
- **Alternatives:** platform-level protection (CDN, WAF); account lockout with care (can be abused).
- **Related:** D25.
