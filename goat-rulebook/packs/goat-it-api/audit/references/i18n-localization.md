# I18N — Internationalization & localization

Internationalization of the Goat It API across its supported locales: the Accept-Language handling pipeline and fallback behavior, the shared locale domain, per-locale content storage and retrieval, translation-completeness rules, and the applicable-locales policy. Checks verify that the implementation matches the documented localization contract and that the documented Known limitations are the only divergences.

**Decision doc:** `docs/i18n.md` (section `## GOAT audit decisions`). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** HTTP contract/error shape → API · response payload shape → PERF · domain rules on localized content → LOGIC

## Contents

- [1. Accept-Language detection and fallback](#1-accept-language-detection-and-fallback)
- [2. Locale domain](#2-locale-domain)
- [3. Per-locale content storage and retrieval](#3-per-locale-content-storage-and-retrieval)
- [4. Translation completeness](#4-translation-completeness)
- [5. Applicable-locales policy](#5-applicable-locales-policy)
- [Sources](#sources)

## 1. Accept-Language detection and fallback

- **[I18N-LOCALIZATION-EVERY-ROUTE] Localization runs on every route** — The localization middleware applies to every route and reading localization from a request it never processed fails with HTTP 500, so no localized endpoint serves unlocalized content.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/app/app.module.ts`, `src/shared/infrastructure/http/middlewares/localization/**`, `src/shared/infrastructure/http/decorators/localization/**` · Src: [5], [6], project: docs/i18n.md
- **[I18N-FIRST-LOCALE-CONSIDERED] Only the first locale is considered** — The Accept-Language pipeline resolves only the first language subtag of the header, ignoring region subtags, quality values and further locales.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/infrastructure/http/middlewares/localization/**` · Src: [1], [2], [3], project: docs/i18n.md
- **[I18N-WILDCARD-MISSING-HEADER-FALLBACK] Wildcard and missing header resolve to the fallback** — A wildcard value and a missing Accept-Language header both resolve to the configured fallback locale; a missing header sets both request locale and fallback locale to it, while a wildcard uses the fallback as the request locale.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/infrastructure/http/middlewares/localization/**` · Src: [2], project: docs/i18n.md
- **[I18N-UNKNOWN-LOCALE-REJECTED] Unknown locale is a 400, never a silent fallback** — An unrecognized locale value returns HTTP 400 listing the supported locales; it never falls back silently.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/infrastructure/http/middlewares/localization/**` · Src: [2], project: docs/i18n.md
- **[I18N-RESOLVED-OPTIONS-REQUEST-ACCESSOR] Resolved options ride the request** — The resolved locale and fallback locale are attached to each request and consumed through the documented localization accessor on every game-facing localized endpoint.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/infrastructure/http/types/fastify/**`, `src/contexts/question/infrastructure/http/controllers/**`, `src/contexts/question-theme/infrastructure/http/controllers/**` · Src: [5], [6], project: docs/i18n.md
- **[I18N-FALLBACK-LOCALE-CONFIGURED-VALIDATED] Fallback locale configured and validated** — The fallback locale setting is validated against the supported locale set, defaults to the documented default value, and every tracked environment template sets it to the documented fallback value.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/infrastructure/api/config/schemas/**`, `src/infrastructure/api/config/constants/**`, `env/**` · Src: [7], project: docs/i18n.md
- **[I18N-PARSING-CONTRACT-CONSISTENT] Parsing contract holds end to end** — Locale resolution on game endpoints follows the documented Accept-Language parsing contract end to end.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [2], [3], project: docs/i18n.md

## 2. Locale domain

- **[I18N-LOCALE-SET-SINGLE-SOURCE] The locale set has one source** — The supported locale set is declared once, and every other locale definition derives from or references that single declaration.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/domain/value-objects/locale/**` · Src: [4], project: docs/i18n.md
- **[I18N-LOCALE-MEMBERSHIP-SINGLE-RULE] One locale membership rule** — The locale membership guard performs the same membership check against the single supported locale set as the middleware; no second locale list or divergent membership check exists.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/domain/value-objects/locale/**` · Src: [4], project: docs/i18n.md
- **[I18N-LOCALE-LABELS-EXAMPLES-COMPLETE] Locale labels and examples complete** — Every supported locale has a label and a sample string used for API documentation, with no locale missing from either mapping.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/shared/domain/value-objects/locale/**`, `src/shared/application/dto/zod/validators/localization/**` · Src: [4], project: docs/i18n.md

## 3. Per-locale content storage and retrieval

- **[I18N-LOCALIZED-VALUES-PARTIAL-RECORDS] Localized values are partial per-locale records** — Localized values persist as partial per-locale records with one optional field per supported locale, absent when untranslated, across every localized value shape.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/infrastructure/persistence/mongoose/schemas/localized-text/**`, `src/shared/infrastructure/persistence/mongoose/schemas/localized-texts/**`, `src/shared/domain/value-objects/locale/**` · Src: [4], project: docs/i18n.md
- **[I18N-QUESTION-CONTENT-LOCALIZATION-COMPLETE] Question content localization is complete** — Every question content field the domain marks localized is a localized subdocument with the documented required or optional status.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/infrastructure/persistence/mongoose/schemas/question-content/**` · Src: [4], project: docs/i18n.md
- **[I18N-THEME-CONTENT-LOCALIZATION-COMPLETE] Theme content localization is complete** — Every theme content field the domain marks localized is a mandatory localized subdocument.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question-theme/infrastructure/persistence/mongoose/schemas/**` · Src: [4], project: docs/i18n.md
- **[I18N-LOCALE-FALLBACK-RESOLUTION] Locale then fallback resolution** — Localized value resolution returns the requested-locale value when present and otherwise the fallback-locale value; the documented missing-translation warning is emitted only when both are missing.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/shared/application/mappers/localization/**` · Src: [4], project: docs/i18n.md
- **[I18N-GAME-ADMIN-LOCALIZATION] Game vs admin localization** — Game responses expose text resolved to the request locale, while admin responses expose the full stored per-locale records and applicable locale set for editing.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/mappers/**`, `src/contexts/question-theme/contracts/dto/**` · Src: [4], project: docs/i18n.md

## 4. Translation completeness

- **[I18N-FULLY-TRANSLATED-SINGLE-DEFINITION] One definition of fully translated** — Fully translated means every mandatory localized field has a value in every applicable locale and every optional field is either absent or has a value in every applicable locale; the definition is documented once and matches the completeness filters.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/shared/application/dto/zod/validators/translation-completeness/**`, `src/shared/infrastructure/persistence/mongoose/helpers/**` · Src: [7], project: docs/i18n.md
- **[I18N-COMPLETENESS-FIELD-SPECS-SINGLE-SOURCED] Translation-completeness field specs are single-sourced** — Every translation-completeness field specification matches the documented mandatory and optional fields and is declared once in persistence constants consumed by the pipelines.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/infrastructure/persistence/mongoose/constants/**`, `src/contexts/question-theme/infrastructure/persistence/mongoose/constants/**` · Src: [4], project: docs/i18n.md
- **[I18N-DYNAMIC-STATIC-EVALUATION] Dynamic vs static evaluation** — Dynamic completeness evaluation uses the document's own applicable locale set, or the full supported set when that set is absent or empty, while static evaluation uses the full supported set; the modes match the documented evaluation contract.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/infrastructure/persistence/mongoose/helpers/**`, `src/contexts/question/infrastructure/persistence/mongoose/repository/helpers/**`, `src/contexts/question-theme/infrastructure/persistence/mongoose/repository/helpers/**` · Src: [4], project: docs/i18n.md
- **[I18N-FULL-TRANSLATION-FILTER-SEMANTICS] Full-translation filter semantics** — The admin list endpoints accept the documented full-translation filter, where a true value returns only complete resources and a false value returns only incomplete ones.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/application/dto/constants/**`, `src/contexts/question/infrastructure/persistence/mongoose/repository/helpers/**`, `src/contexts/question-theme/infrastructure/persistence/mongoose/repository/helpers/**` · Src: [7], project: docs/i18n.md
- **[I18N-COMPLETENESS-STATS] Completeness stats** — Question and theme statistics report the documented translation-completeness breakdown into fully translated and incomplete resources.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/pipelines/**`, `src/contexts/question-theme/infrastructure/persistence/mongoose/repository/pipelines/**`, `src/shared/application/dto/zod/validators/translation-completeness/**` · Src: [7], project: docs/i18n.md
- **[I18N-RANDOM-QUESTIONS-REQUESTED-LOCALE-TRANSLATION] Random questions require requested-locale translation** — The public random endpoint requires every present localized field to be translated in the requested locale, so untranslated text is never served to the game.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/**` · Src: [4], project: docs/i18n.md
- **[I18N-WRITE-TIME-COMPLETENESS-ABSENT] No write-time completeness enforcement** — Completeness conditions are read-side database query expressions only; untranslated content stays storable by design and is surfaced by the completeness filter.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/shared/infrastructure/persistence/mongoose/helpers/**`, `src/contexts/question/application/dto/**` · Src: [4], project: docs/i18n.md

## 5. Applicable-locales policy

- **[I18N-ABSENT-EMPTY-ALL-LOCALES] Absent or empty means all locales** — An absent or empty applicable locale set means the full supported locale set, applied identically in the completeness expression and the public locale filter so the two cannot diverge.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/helpers/**`, `src/shared/infrastructure/persistence/mongoose/helpers/**` · Src: [4], project: docs/i18n.md
- **[I18N-CREATION-MODIFICATION-LOCALE-BOUNDS] Creation and modification bounds** — Creation accepts the locale restriction as optional with the documented minimum, maximum and uniqueness rules; modification accepts an empty array to clear the restriction.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `src/contexts/question/application/dto/zod/validators/**`, `src/contexts/question/application/dto/question-modification/**` · Src: [7], project: docs/i18n.md
- **[I18N-PUBLIC-ENDPOINTS-REQUESTED-LOCALE-FILTER] Public endpoints filter by requested locale** — The public list and random endpoints match a question only when its applicable locale set is absent, empty or contains the requested locale, so a locale-restricted question never surfaces to other locales.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `src/contexts/question/infrastructure/persistence/mongoose/repository/helpers/**`, `src/contexts/question/application/mappers/**` · Src: [4], project: docs/i18n.md
- **[I18N-LOCALE-RESTRICTION-ENTITY-SPECIFIC] Locale restriction is entity-specific** — Only entities the domain documents as restrictable carry a per-locale restriction; every other entity is localized in all locales, matching the documented scope.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `src/contexts/question/domain/types/**`, `src/contexts/question-theme/infrastructure/persistence/mongoose/schemas/**` · Src: [4], project: docs/i18n.md

## Sources

[1] Internationalization Quick Tips for the Web (W3C): https://www.w3.org/International/quicktips/ (fetched 2026-11-04)
[2] Accept-Language used for locale setting (W3C i18n Q&A): https://www.w3.org/International/questions/qa-accept-lang-locales (fetched 2026-11-04)
[3] Accept-Language (MDN): https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Accept-Language (fetched 2026-11-04)
[4] Localization best practices for developers (Mozilla l10n): https://mozilla-l10n.github.io/documentation/localization/dev_best_practices.html (fetched 2026-11-04)
[5] NestJS — Middleware: https://docs.nestjs.com/middleware (fetched 2026-11-04)
[6] NestJS — Custom route decorators: https://docs.nestjs.com/custom-decorators (fetched 2026-11-04)
[7] Zod — API reference: https://zod.dev/api (fetched 2026-11-04)
