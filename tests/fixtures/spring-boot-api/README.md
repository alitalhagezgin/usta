# Library API

REST API for a small lending library: books, members and loans.

## Run locally

```bash
docker compose up -d        # starts PostgreSQL using the values in .env
./mvnw spring-boot:run -Dspring-boot.run.profiles=dev
```

## Design notes

- Layered packages (`controller` → `service` → `repository`) because the team
  already knew this layout from previous Spring projects.
- Flyway owns the schema; Hibernate only validates it (`ddl-auto: validate`).
- A member can hold at most `library.max-active-loans` books at once.
