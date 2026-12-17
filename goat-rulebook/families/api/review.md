## API and backend stack defaults (api family)

These are generic api-family defaults. Repository-specific facts in `AGENTS.md`, `docs/architecture.md` and the repository's own docs are authoritative and extend or override them.

- **Layered architecture:** domain (types, value objects, errors, repository contracts/ports) → application (commands, use cases, DTOs, mappers) → infrastructure (HTTP controllers, DTO wrappers, persistence adapters and modules). The domain layer is pure (no framework, I/O or validation-library dependency); the application layer is framework-free; infrastructure owns HTTP and database access.
- **Repository pattern:** port interface + injection token live in the domain repository area; the implementation lives in infrastructure; registration uses a token-to-implementation provider.
- **DTO pattern:** request/response shapes use a dedicated schema file with strict object schemas, field descriptions and examples, plus a thin framework wrapper file. Response shapes use `z.strictObject`.
- **Errors:** custom errors extend `Error` and set `this.name`. Every domain error is either mapped to a specific client-actionable 4xx by the global exception filter or intentionally falls through to 500 with a recorded justification.
- **Domain rules:** pure predicates (`is*`, `has*`, `can*`), `ensure*` policies and helper functions live in the domain rules area, not in controllers, DTOs or persistence.
- **CRUD verbs:** use `Create`, `Modify` (not `Update`), `Archive`, `Find`, `Remove`.
- **TypeScript strictness:** no `any`; explicit return types; explicit accessibility modifiers; constructor injection with `private readonly`; no enums (use `as const` objects/unions); no `switch`/`case`; boolean names use prefixes (`is`, `has`, `can`, etc.).
- **Logging:** never `console.log`; use the repository's logger abstraction.
- **Imports and exports:** path aliases only (no relative imports in source); `node:` protocol for built-ins; named exports only; respect dependency direction rules.
- **Tests:** colocated `*.spec.ts` owned by the source unit; plain use cases are instantiated directly, Nest classes use `Test.createTestingModule`; every module has a colocated `.module.spec.ts`. Test conventions are detailed in `audit/unit-tests.md` and the repository's unit-test docs.
- **Framework safety:** register every new controller, use case, repository, provider and module in its NestJS module; framework-discovered paths and aliases must match the architecture guide.
