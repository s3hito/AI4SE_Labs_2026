# Core domain

Defines the backend-neutral feature-toggle runtime and its primary API. `DragonRider` coordinates the feature repository, property store, event repository, and authorization behavior; `Feature`, typed properties, and flipping strategies model the domain.

Key package areas include `core` for feature storage contracts, `property` and `property.store` for typed properties and their contract, `audit.repository` for events, `strategy` for toggle decisions, `cache` for cache decorators, and `security` for authorization contracts. Keep vendor/framework adapters in other modules. Tests in this module establish core behavior; shared storage contract suites are in `dragon-rider-test`.
