# Repository guide

This directory is the DRAGONRIDER Maven project, a Java library for runtime feature toggles and associated properties, authorization, strategies, persistence, web access, and operational tools. It is a multi-module project; use the relevant module rather than adding unrelated responsibilities to `dragon-rider-core`.

## Architecture

- `dragon-rider-core` defines the feature/property domain, the `DragonRider` facade, and the storage contracts (`RelicVault`, `PropertyStore`, and `EventRepository`). Store modules adapt those contracts to external systems; JSON serialization helpers live in `dragon-rider-utils-json`.
- `dragon-rider-rune-ward` integrates the core with Spring, including annotation/AOP-based feature flipping. `dragon-rider-security-spring` supplies a Spring Security authorization adapter.
- Store modules are independent persistence or cache integrations. Their root-level `AGENTS.md` files name the backend and local concerns; keep backend-specific code there and preserve the core contracts.
- `dragon-rider-web` provides the MVC/UI layer. `dragon-rider-webapi` defines the REST resources, while `dragon-rider-webapi-gryphon-codex` supplies the Jersey runtime, filters, and security integration.
- `dragon-rider-test` contains shared abstract contract tests and fixtures. Store implementations should extend the appropriate support suites when their behavior matches those contracts.
- `dragon-rider-herald-hall` is the command-line/SSH interface; `dragon-rider-citadel-watch` exposes management through JMX; `dragon-rider-strategy-oracle-brew` integrates Drools strategies.

## Build and tests

The root `pom.xml` aggregates the primary modules. Shared Maven settings target Java 8 and use JUnit 4. Run commands from this directory:

```shell
mvn test
mvn clean verify
mvn -pl dragon-rider-core -am -Dtest=FeatureTest -Dsurefire.failIfNoSpecifiedTests=false test
mvn -pl <module> -am package
```

The first command runs unit tests; `*IT` integration tests are bound to Maven's `integration-test` phase and are included by `verify`. Replace `FeatureTest` with a test class name for a focused run. There is no separate linter configured in the project POMs.

`dragon-rider-store-spring-sky-charter` is present in the checkout but is not listed in the parent POM's `<modules>`, so root reactor commands do not include it. Its dependencies may need to be available in the local Maven repository before building that POM independently.

## Conventions and boundaries

- Keep Java source and APIs compatible with the project's Java 8 compiler target.
- Persistence adapters should implement the core store interfaces and preserve their validation, missing-item, and exception behavior. Reuse shared JSON mappers and `dragon-rider-test` contract suites where applicable.
- Core behavior should remain backend-neutral. Spring, servlet/Jersey, database, cache, and command-line integrations belong in their corresponding modules.
- Follow the existing Maven module and package boundaries; most modules include their own `src/main` and `src/test` trees. Module-specific `AGENTS.md` files describe implementation focus and package roles.
- The parent POM distinguishes unit tests from `*IT` tests; do not rename integration tests if they are expected to run in the integration-test phase.
