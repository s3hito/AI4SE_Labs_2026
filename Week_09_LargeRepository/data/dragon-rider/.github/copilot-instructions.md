# Copilot instructions

DRAGONRIDER is a Java 8-targeted, multi-module Maven library for feature toggles. Read the root `AGENTS.md` for the cross-module architecture and consult the nearest module `AGENTS.md` before changing a module.

## Build and test

Run from the repository root:

```shell
mvn test
mvn clean verify
mvn -pl <module> -am package
mvn -pl dragon-rider-core -am -Dtest=FeatureTest -Dsurefire.failIfNoSpecifiedTests=false test
```

`mvn test` runs unit tests. Tests named `*IT` are bound to the `integration-test` phase, so use `mvn clean verify` to include them. For one test, replace `FeatureTest` with its class name and replace `dragon-rider-core` with the owning module. `-am` builds required reactor dependencies; `failIfNoSpecifiedTests=false` allows upstream modules without that test class. The POMs do not configure a separate lint command.

`dragon-rider-store-spring-sky-charter` is not listed in the parent reactor's `<modules>` and will not be built by root reactor commands.

## Architecture and implementation boundaries

- `dragon-rider-core` owns the domain and backend-neutral store contracts (`RelicVault`, `PropertyStore`, `EventRepository`). Keep integration details out of core.
- Storage/cache modules adapt those contracts to their external backends. Preserve contract behavior and use the shared abstract tests in `dragon-rider-test` where applicable.
- `dragon-rider-utils-json` centralizes JSON mapping; `dragon-rider-rune-ward` and `dragon-rider-security-spring` provide Spring integration.
- The REST contract is in `dragon-rider-webapi`; Jersey runtime and request/security filters are in `dragon-rider-webapi-gryphon-codex`. The MVC UI is separate in `dragon-rider-web`.
- The project targets Java 8, uses Maven module POMs and JUnit 4, and separates `*IT` integration tests from unit tests.
