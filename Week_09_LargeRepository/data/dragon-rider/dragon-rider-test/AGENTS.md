# Shared test support

Provides reusable JUnit test support, fixtures, and abstract contract suites for DRAGONRIDER implementations. The `store`, `propertystore`, `audit`, and `cache` areas exercise the corresponding core contracts. Backend modules should subclass these suites and supply backend setup/cleanup rather than duplicate the common assertions.
