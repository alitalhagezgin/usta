# Stack: Spring Boot

Covers Spring Boot with Maven or Gradle, Spring MVC, Spring Data JPA, Spring
Security and Flyway/Liquibase. Loaded when the scan reports `spring-boot`.

Read the Spring Boot version from `pom.xml` (parent) or `build.gradle` (plugin).
Boot 3 needs Java 17+ and uses `jakarta.*` imports instead of `javax.*`.

## Contents

1. Folder structure: what is required (🔒) and what is chosen
2. Request lifecycle
3. Beans, injection and proxies
4. JPA and transactions
5. Configuration
6. Common problems in generated projects
7. Official documentation

---

## 1. Folder structure

| Path or file | Role | Label |
|---|---|---|
| `src/main/java/<package>/` | Application code | 🔒 Maven/Gradle convention |
| `src/main/resources/` | `application.properties`/`.yml`, `static/`, `templates/`, `db/migration/` | 🔒 convention |
| `src/test/java/` | Tests | 🔒 convention |
| `pom.xml` or `build.gradle(.kts)` | Build, dependencies, Boot version | 🔒 |
| `mvnw`/`gradlew` + wrapper folder | Pins the build tool version | ✅ |
| Class with `@SpringBootApplication` in the root package | Entry point; component scanning starts at its package | 🔒 (classes outside its package tree are not found) |
| `controller/ service/ repository/ model|entity/ dto/ config/` | Layering habit | 🤷 (✅ for small and mid apps) |
| Packages by feature (`book/`, `loan/`) | Alternative layout | 🤷 |
| `db/migration/V1__init.sql` | Flyway's default location and naming | 🔒 when Flyway is used |

## 2. Request lifecycle

```
HTTP request → embedded Tomcat
  └─▶ servlet filters (Spring Security's SecurityFilterChain: CORS, CSRF, authentication)
        └─▶ DispatcherServlet
              └─▶ HandlerMapping finds @GetMapping/@PostMapping method
                    └─▶ interceptors (preHandle)
                          └─▶ argument binding: @PathVariable, @RequestParam, @RequestBody (Jackson) + @Valid
                                └─▶ @RestController method
                                      └─▶ @Service (transaction proxy around @Transactional methods)
                                            └─▶ Spring Data repository proxy → Hibernate → JDBC (HikariCP pool) → DB
                                └─▶ return value → Jackson → JSON response
Exception anywhere → @RestControllerAdvice / @ExceptionHandler → error response
```

Teaching points:
- Without Spring Security on the classpath there is no authentication at all. With it and no config, everything requires login (default user).
- `@Valid` is what triggers Bean Validation; annotations on the DTO alone do nothing.
- Validation failures throw `MethodArgumentNotValidException` (400) before the controller method runs.

## 3. Beans, injection and proxies

- A bean is an object Spring creates and manages: `@Component`, `@Service`, `@Repository`, `@Controller`, `@Configuration` + `@Bean`.
- Constructor injection is ✅ (fields can be `final`; with one constructor, `@Autowired` is optional). Field injection is 🤷 in tests and small apps, a maintainability note in large classes.
- Spring adds behaviour through proxies: `@Transactional`, `@Async`, `@Cacheable`, `@PreAuthorize`. Proxies only intercept **public calls from another bean**. A call from the same class (`this.method()`) or to a private method skips them: 🔒 Spring AOP rule, often the cause of "my transaction didn't work".
- Injecting `java.time.Clock` instead of calling `LocalDate.now()` makes date logic testable: ✅.

## 4. JPA and transactions

| Topic | Rule or default | Teaching point |
|---|---|---|
| Entities | `@Entity` + `@Id`; needs a no-arg constructor | 🔒 JPA rule |
| Repositories | `interface BookRepository extends JpaRepository<Book, Long>` | Spring Data writes the implementation |
| Derived queries | `findByAuthorAndYear(...)` parsed from the method name | 🔒 naming rule |
| Relations | `@ManyToOne` eager by default; `@OneToMany` lazy by default | Lazy access outside a transaction → `LazyInitializationException` |
| `spring.jpa.open-in-view` | `true` by default (Boot logs a warning) | Hides lazy-loading problems; keeps DB connections during view rendering |
| `spring.jpa.hibernate.ddl-auto` | `create-drop` for embedded DBs, else `none` | `update` in production is ⚠️ high |
| Transactions | `@Transactional` on service methods | Read-modify-write without a transaction or lock → race (⚠️) |
| Optimistic locking | `@Version` field | Detects concurrent updates |

## 5. Configuration

- `application.properties` or `application.yml` in `src/main/resources/` (🔒 default location).
- Profiles: `application-<profile>.yml`, activated by `spring.profiles.active` (env `SPRING_PROFILES_ACTIVE`).
- `${DB_PASSWORD}` placeholders read env variables; `${DB_PASSWORD:changeme}` adds a default that can hide a missing secret.
- `@ConfigurationProperties` + `@Validated` gives typed, validated config: ✅.
- Actuator (`/actuator/*`) exposes only `health` over HTTP by default; exposing more needs access control.

## 6. Common problems in generated projects

| Problem | Where to look | Label |
|---|---|---|
| `allowedOrigins("*")` with credentials, or CORS `*` on a private API | `CorsConfig`, `WebMvcConfigurer`, `@CrossOrigin` | ⚠️ medium-high |
| `csrf().disable()` / `csrf(c -> c.disable())` on a cookie-session app | `SecurityFilterChain` | ⚠️ high |
| `permitAll()` on routes that change data | `SecurityFilterChain` | ⚠️ high |
| No ownership check (`findById(id)` for user-owned data) | services, controllers | ⚠️ high |
| `ddl-auto=update` in a production profile | `application*.yml` | ⚠️ high |
| Entities returned from controllers | `ResponseEntity<Entity>` | ⚠️ medium (leaks fields, lazy errors) |
| Lombok `@Data` on JPA entities | entity classes | ⚠️ low-medium (`equals`/`hashCode`/`toString` over relations) |
| `@Transactional` on private methods or self-calls | services | ⚠️ medium (no transaction) |
| Check-then-act without a lock (e.g. last copy borrowed twice) | services | ⚠️ medium-high |
| N+1 from lazy relations in loops | services, mappers | ⚠️ low-medium |
| H2 console enabled outside dev | properties | ⚠️ high |
| Passwords or keys in committed properties | `application*.properties` | ⚠️ high (name the file, never quote the value) |
| `e.printStackTrace()` / `System.out.println` | anywhere | 🤷, maintainability |
| Wrapper version differs from the documented Maven/Gradle version | `.mvn/wrapper/maven-wrapper.properties` | 🤷, note it |

## 7. Official documentation

- Spring Boot: https://docs.spring.io/spring-boot/
- Spring Framework (MVC, transactions, AOP): https://docs.spring.io/spring-framework/reference/
- Spring Data JPA: https://docs.spring.io/spring-data/jpa/reference/
- Spring Security: https://docs.spring.io/spring-security/reference/
- Jakarta Bean Validation: https://beanvalidation.org
- Hibernate ORM: https://hibernate.org/orm/documentation/
- Flyway: https://documentation.red-gate.com/flyway
- Maven: https://maven.apache.org/guides/
