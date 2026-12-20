# LOGIC — Domain logic & data correctness

Correctness of the Goat It game domain: the question feed (random batches, prefetch, exclusion list, restart on filter change), the derived game page state machine and its terminal states, game settings and filters, the theme catalog, locale switches during play, the persisted preference cookies, and the agreement between client constants, shared schemas, server mappers and the upstream schema contract. Checks also verify that the product rules and the release notes describe what the code actually does.

The bar is that the game never shows a wrong, stale, duplicated or hollow state, never loses or restores questions across async races, and never throws on corrupted persisted data. Platinum aims raise the bar from documented and statically verified to versioned persisted data, runtime-proven state transitions and a consistency gate between rules, release notes and behavior.

**Decision doc:** `docs/game-logic.md` (planned new doc; section `## GOAT audit decisions`; the product rules in `content/*/rules.md` are the product-rule source). **Not in this category:** timeouts, retries, cancellation primitive, proxy limit clamping, upstream DTO strictness and generic resilience → REL · error copy, toasts, empty/terminal screen presentation → UX · store layering, mutation boundary, file placement → ARCH · translation completeness and locale routing → I18N · cookie flags, consent and stored personal data → PRIV · cookie security attributes → SEC · test coverage of flows → TEST. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. Conformance to rules, specs and changelog claims](#1-conformance-to-rules-specs-and-changelog-claims)
- [2. State-machine completeness](#2-state-machine-completeness)
- [3. Async ordering and races](#3-async-ordering-and-races)
- [4. Dedup and invariants](#4-dedup-and-invariants)
- [5. Persisted-state evolution](#5-persisted-state-evolution)
- [6. Client/server agreement](#6-clientserver-agreement)
- [7. Locale and settings changes mid-flow](#7-locale-and-settings-changes-mid-flow)
- [8. Platinum aims](#8-platinum-aims)
- [Sources](#sources)

## 1. Conformance to rules, specs and changelog claims

- **[LOGIC-PLAYABLE-SURFACE-INFORMATION] Card delivers what the rules promise** — Every playable question surface exposes all information the documented rules promise to the game master, and no documented rule describes information that the domain question type or the surface does not provide.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `content/*/rules.md`, `shared/types/question.types.ts`, `app/components/domain/game/GameQuestionCard/**` · Src: [6], project: content/fr/rules.md
- **[LOGIC-RULES-MECHANICS-LOCALE-PARITY] Rules mechanics identical in every locale** — Every locale's rules document states the same game mechanics as the reference-locale rules document; no locale adds, drops or changes a rule.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `content/*/rules.md` · Src: [9], project: content/fr/rules.md
- **[LOGIC-RELEASE-NOTE-CLAIMS-IMPLEMENTED] Release-note claims are implemented** — Each behavior promised in the latest release notes' improvement and fix entries maps to an implementing domain code path; a claim with no implementing code path is a finding.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `content/*/changelog/*.md`, `CHANGELOG.md`, `app/composables/domain/**` · Src: project: content/fr/changelog/1.10.0.md, project: CHANGELOG.md
- **[LOGIC-DOMAIN-CONTRACT-MATCHES-CODE] Documented domain contract matches the code** — The documented game-state contract equals the implementation, and a change to any of its documented values updates the documentation in the same change.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/composables/domain/useGame/**`, `app/composables/domain/useGameQuestionFeed/**` · Src: project: docs/jsdoc.md, project: docs/architecture.md §4.2, project: docs/game-logic.md
- **[LOGIC-FILTER-PERSISTENCE-END-TO-END] Filter persistence holds end to end** — After filters are applied and the page reloads, the filters surface shows the same selections and the first question request sends the same filters; the game state resets to defaults only when the stored value is invalid.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [10], project: content/fr/changelog/1.10.0.md

## 2. State-machine completeness

- **[LOGIC-SINGLE-DERIVED-GAME-STATE] Single derived game state** — The game page state is a closed union computed in exactly one place through mutually exclusive branches; consumers read it and never re-derive a terminal state from raw feed flags.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/composables/domain/useGame/**`, `app/components/domain/game/GameStateRenderer/**` · Src: [7], project: docs/architecture.md §4.2
- **[LOGIC-FAILURE-EXHAUSTION-EMPTY-DISTINCT] Failure, exhaustion and empty filters stay distinct** — A failed batch, a successful empty batch without narrowing filters and a successful empty batch with narrowing filters each set only their own documented flag; no code path turns a failed fetch into game over or into the no-matching-filters state.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/composables/domain/useGameQuestionFeed/**`, `app/composables/domain/useGame/**` · Src: [3], [7], project: docs/architecture.md §4.3
- **[LOGIC-UPSTREAM-FAILURE-RENDERS-ERROR] Upstream failure renders the error state** — With the random-questions route forced to fail (server error, timeout or malformed payload), the game shows the error state and never the game-over or empty-filters screens; a forced empty success with default settings shows game over.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [3], [7], [8]
- **[LOGIC-SUPERSEDED-RESULTS-NO-STATE-WRITE] Superseded results leave game state untouched** — Every game consumer of a superseded async result returns before any flag write, state write or toast, and a superseded batch never sets a fetch-error, exhaustion or no-matching-filters flag.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/composables/domain/**`, `app/App.vue`, `shared/types/async-result.types.ts` · Src: [1], project: docs/architecture.md §4.3
- **[LOGIC-NO-STUCK-OR-HOLLOW-STATE] No stuck or hollow state** — No flag combination yields the loading state while nothing is pending after the first fetch has settled, none yields the playing state without a current question, and an index past the buffer with no pending fetch resolves to a terminal state.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/composables/domain/useGame/**`, `app/composables/domain/useGameQuestionFeed/**` · Src: [6], [7]
- **[LOGIC-TERMINAL-STATES-EXIT-TRANSITIONS] Terminal states have exit transitions** — Every terminal state offers the documented recovery transition, each recovery clears the terminal flags before it refetches, and a successful non-empty batch returns the state to playing.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/composables/domain/useGame/**`, `app/composables/domain/useGameQuestionFeed/**` · Src: [7], [9]
- **[LOGIC-ONE-TERMINAL-STATE-DEFINITION] One terminal-state definition** — A single terminal-state definition lists exactly the documented terminal states, and play-time features gate on that definition or on an explicit playing test, never on a private list of states.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/utils/domain/game/helpers/game-state/**`, `app/composables/domain/useGameTutorialInvitation/**`, `app/composables/domain/useGameTutorial/**`, `app/composables/domain/useGameLeaveConfirmation/**` · Src: project: docs/architecture.md §4.5
- **[LOGIC-NAVIGATION-WITHIN-BUFFER] Navigation stays within the buffer** — Advancing does nothing in game over, going back does nothing at the first question, the current index never leaves the buffer bounds, and the route-leave confirmation applies only while the state is playing, read at navigation time.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/composables/domain/useGame/**`, `app/composables/domain/useGameLeaveConfirmation/**` · Src: [6]

## 3. Async ordering and races

- **[LOGIC-STALE-BATCH-DROPPED-AFTER-FILTER-CHANGE] Stale batch dropped after a filter change** — A restart with new filters supersedes any in-flight question request on the same lane, so a batch requested with the previous filters is never appended after the restart has truncated the buffer.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/stores/domain/game/**`, `app/composables/domain/useGameQuestionFeed/**`, `app/composables/domain/useGameSettingsSync/**` · Src: [1], [4]
- **[LOGIC-RESTART-ONLY-ON-FILTER-CHANGE] Restart only on a real filter change** — The settings synchronization deep-compares the current fetch filters with the last applied ones and records the new filters as applied before awaiting the restart, so concurrent triggers cause at most one restart per distinct filter set.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/composables/domain/useGameSettingsSync/**`, `app/composables/domain/useGameFetchFilters/**` · Src: [1]
- **[LOGIC-PREFETCH-ONCE-PER-THRESHOLD] Prefetch fires once per threshold crossing** — The prefetch sends at most one batch each time the current index crosses the documented prefetch threshold, is skipped while a batch is pending, after exhaustion and while the no-matching-filters flag is set, and resets its guard only when the pending batch settles.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/composables/domain/useGameQuestionFeed/**` · Src: [1]
- **[LOGIC-NO-DOUBLE-SUBMIT-GAME-ACTIONS] No double submit on game actions** — Every game action that triggers a restart or refetch exposes a pending state that disables its control, so two rapid activations produce one effective restart or refetch.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/composables/domain/useGameFiltersModal/**`, `app/composables/domain/useGame/**`, `app/components/domain/game/GameQuestionsFiltersModal/**` · Src: [1], [4]
- **[LOGIC-TRANSLATION-KEEPS-APPENDED-QUESTIONS] Translation never drops appended questions** — Re-translating on a locale switch replaces only the questions matching the translation result in snapshot order, and questions appended after the snapshot are kept, either because the append is prevented or because the result is merged into the current buffer.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/composables/domain/useGameQuestionTranslation/**`, `app/stores/domain/game/**` · Src: [1], project: content/fr/changelog/1.10.0.md
- **[LOGIC-TRANSLATION-NEVER-RESTORES-TRUNCATED] Translation never restores truncated questions** — A translation result that settles after a restart has truncated the buffer cannot bring back the dropped upcoming questions, because the restart supersedes the translation or the replacement applies only to questions still in the buffer.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/composables/domain/useGameQuestionTranslation/**`, `app/composables/domain/useGameQuestionFeed/**` · Src: [1]
- **[LOGIC-OFFLINE-FAILURE-STILL-REACHES-ERROR] A failed batch reaches error state even when the toast is skipped** — When a batch fails while the browser is confirmed offline, the notification is skipped but the fetch-error flag is still set, so the state machine reaches the error state and a retry is available.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/composables/domain/useGameQuestionFeed/**` · Src: [3], [8]

## 4. Dedup and invariants

- **[LOGIC-BUFFER-IDS-UNIQUE-IDEMPOTENT-APPEND] Buffer ids are unique and appends are idempotent** — Appending a fetched batch adds only questions whose identifier is not already buffered and returns only those newly appended questions, so replaying a request after an ambiguous failure never adds a duplicate buffer entry.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/stores/domain/game/**` · Src: [2]
- **[LOGIC-EXHAUSTION-ONLY-ON-TRUE-EXHAUSTION] Exhaustion only on true exhaustion** — Game over is declared only when the upstream returns no question for the current filters and exclusion list; a batch whose questions are all already buffered is not reported as exhaustion unless the documented game logic states that choice.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/composables/domain/useGameQuestionFeed/**`, `app/stores/domain/game/**` · Src: [7], project: docs/architecture.md §4.3, project: docs/game-logic.md
- **[LOGIC-EXCLUSION-LIST-NEWEST-FIRST-CAPPED] Exclusion list is newest-first, deduplicated and capped** — The exclusion list walks the buffer from newest to oldest, drops duplicate identifiers and stops at the documented cap; the first request of a game omits it and later requests never send an empty list.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/composables/domain/useGameQuestionFeed/helpers/**`, `app/composables/domain/useGameQuestionFeed/**` · Src: [1], [5], project: docs/game-logic.md
- **[LOGIC-ADULT-CONTENT-OFF-BY-DEFAULT] Adult content follows the documented opt-in policy** — The adult-content setting follows the documented opt-in policy: a missing or invalid stored value falls back to the documented default, and every question request excludes adult content unless the player explicitly enabled it.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/stores/domain/game-settings/**`, `app/utils/domain/game/helpers/game-questions-filters/**` · Src: [10], project: docs/game-logic.md
- **[LOGIC-FILTER-SELECTIONS-NEVER-EMPTY] Filter selections are never empty** — Persisted multi-value filter selections always hold at least one known value, empty or unknown values fall back to every value in the upstream schema order, and a group with every value selected sends no filter key.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/stores/domain/game-settings/**`, `app/utils/domain/game/helpers/game-questions-filters/**` · Src: [5], [6]
- **[LOGIC-STALE-THEME-IDS-RECONCILED] Stale theme ids are reconciled with the catalog** — Saved theme identifiers are intersected with the active catalog, a selection with no surviving active identifier falls back to every active theme, archived themes are never sent, and an empty or unavailable catalog sends no theme filter.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `shared/utils/helpers/question-theme/selection/**`, `app/utils/domain/game/helpers/game-questions-filters/**`, `app/stores/domain/question-theme/**` · Src: [6]
- **[LOGIC-NARROWING-FILTERS-ONE-DEFINITION] Narrowing filters have one definition** — The filter keys treated as narrowing are exactly the narrowing keys the fetch-filter builder can emit, so a new filter group updates both definitions in the same change.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/composables/domain/useGameQuestionFeed/helpers/**`, `app/utils/domain/game/helpers/game-questions-filters/**` · Src: [7]

## 5. Persisted-state evolution

- **[LOGIC-COOKIE-READS-NEVER-THROW] Cookie reads never throw** — Every preference cookie is read as untrusted input and validated before use, so malformed, truncated or wrongly typed values produce defaults and never throw during SSR, hydration or store setup.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `shared/enums/cookie.enums.ts`, `app/composables/domain/useGameSettingsCookie/**`, `app/composables/domain/useChangelogCookie/**`, `app/composables/domain/useGameTutorialInvitation/**`, `shared/utils/helpers/locale/**` · Src: [5]
- **[LOGIC-INVALID-FIELDS-REPAIRED-INDIVIDUALLY] Invalid fields are repaired one by one** — The settings schema repairs each field independently, so one invalid field resets only that field; the repair is reported once and acknowledging it rewrites the normalized value to the cookie (verified: zod 4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/stores/domain/game-settings/**`, `app/composables/domain/useGameSettingsCookie/**` · Src: [5]
- **[LOGIC-CORRUPTED-SETTINGS-COOKIE-SURVIVES] Corrupted settings cookie survives a request** — A request to the game page with a corrupted settings cookie (invalid JSON, wrong types or unknown enum values) succeeds and renders the game with default settings, shows the settings-reset notice exactly once, and shows no notice after a reload.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [5], [10]
- **[LOGIC-PERSISTED-SHAPE-VERSIONING-POLICY] Persisted-shape versioning policy** — Persisted cookie objects carry an explicit version field, or the documented game logic states the unversioned forward-compatible policy and the migration path for a breaking shape change.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/stores/domain/game-settings/**`, `app/composables/domain/useChangelogCookie/**` · Src: [5], project: docs/game-logic.md
- **[LOGIC-PERSISTED-PAYLOADS-BOUNDED] Persisted payloads stay bounded** — Preference cookies store only preferences, never question identifiers, history or answers, and the largest possible serialized settings value stays under the documented size limit.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/stores/domain/game-settings/**`, `app/composables/domain/useGameSettingsCookie/**` · Src: [5], project: docs/game-logic.md
- **[LOGIC-CHANGELOG-STATE-ANNOUNCED-ONCE] Changelog state is announced once and stays monotonic** — The changelog state is set to the latest version without a notification on a first visit, each new version is announced once, the unread indicator stays until the changelog is opened, and an invalid stored state is treated as a first visit.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/composables/domain/useChangelog/**`, `app/composables/domain/useChangelogCookie/**` · Src: project: content/fr/changelog/1.10.0.md

## 6. Client/server agreement

- **[LOGIC-REQUEST-SIZES-FIT-UPSTREAM-CONTRACT] Request sizes fit the upstream contract** — Every client-sent limit stays within the matching bound of the upstream schema package, read from the installed package, so a request never fails upstream validation on size.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/composables/domain/useGameQuestionFeed/**`, `app/composables/domain/useGameQuestionTranslation/**`, `shared/constants/goat-it-api.constants.ts` · Src: [5]
- **[LOGIC-ONE-QUESTION-SHAPE-BOTH-SIDES] One question shape on both sides** — The server mapper output satisfies the shared question schema that client repositories parse, with the same date conversion and unsafe-source filtering rule on both sides, so a field added to the mapper is added to the shared schema in the same change.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `server/utils/goat-it-api/mappers/**`, `shared/schemas/question/**`, `shared/utils/helpers/question/source/**`, `app/repositories/goat-it-api/**` · Src: project: docs/architecture.md §5
- **[LOGIC-DOMAIN-VALUE-LISTS-SINGLE-SOURCE] Domain value lists come from one source** — Every domain value list the upstream schema package exports is consumed from that package in app, shared and server code, and no hand-written copy of such a list exists in the repository.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/stores/domain/game-settings/**`, `app/utils/domain/game/helpers/game-questions-filters/**`, `app/stores/domain/question-theme/**`, `shared/utils/helpers/locale/**` · Src: [5], project: docs/architecture.md §5

## 7. Locale and settings changes mid-flow

- **[LOGIC-QUESTION-LANGUAGE-FOLLOWS-UI-LOCALE] Question language follows the UI locale** — The proxy resolves the upstream locale from the locale preference written by the client locale switch, falling back to the configured default, and after a switch settles every buffered question and the theme catalog are in the new UI locale.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `server/utils/goat-it-api/helpers/goat-it-api-locale/**`, `shared/utils/helpers/locale/**`, `app/composables/domain/useGameQuestionTranslation/**`, `app/App.vue` · Src: [4]
- **[LOGIC-NO-OLD-LOCALE-BATCH-AFTER-SWITCH] No old-locale batch after a switch** — A locale switch cannot leave questions from a batch in the previous locale, because the locale control is disabled while questions are being fetched or a batch that settles after the switch is re-translated or discarded.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/domain/game/GameSettingsModal/**`, `app/composables/domain/useGameQuestionTranslation/**`, `app/composables/domain/useGame/**` · Src: [1], [4]
- **[LOGIC-CATALOG-REFRESH-KEEPS-SELECTION] Catalog refresh keeps the selection** — A theme catalog refetch re-syncs the feed only when the derived fetch filters change, and a failed or superseded refresh keeps the previous catalog and never rewrites the saved theme selection.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/App.vue`, `app/stores/domain/question-theme/**`, `app/composables/domain/useGameSettingsSync/**` · Src: [3], [4]
- **[LOGIC-APPLY-FILTERS-KEEPS-CURRENT-QUESTION] Applying filters keeps the current question** — Applying new settings or filters, including a reset from the empty-filters screen, keeps the displayed question and changes only the upcoming questions.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/composables/domain/useGameQuestionFeed/**`, `app/composables/domain/useGame/**`, `app/composables/domain/useGameFiltersModal/**` · Src: project: content/fr/changelog/1.10.0.md, project: docs/game-logic.md

## 8. Platinum aims

- **[LOGIC-TERMINAL-TRANSITIONS-RUNTIME-PROVEN] Terminal states offer a verified way forward** — Every documented terminal state offers a visible next step, a recovery action or an exit, and activating it in a running game against forced upstream responses ends in the playing state or the documented exit destination.
  Evidence: `runtime` · Diff: ✗ · Target: reach · Severity: medium · Src: [7], [9]
- **[LOGIC-PERSISTED-SHAPES-EXPLICITLY-VERSIONED] Persisted shapes are validated by version** — Every persisted preference object is validated by a schema that discriminates on its explicit version, so every earlier version still parses and migrates to the current shape (verified: zod 4.6).
  Evidence: `static` · Diff: ✓ · Target: reach · Severity: low · Look: `app/stores/domain/game-settings/**`, `app/composables/domain/useChangelogCookie/**` · Src: [5], project: docs/game-logic.md

## Sources

[1] Ch.22 — Addressing Cascading Failures (Google SRE Book) — https://sre.google/sre-book/addressing-cascading-failures/ — fetched 2026-10-31 (Google SRE Book, 2017)
[2] Making retries safe with idempotent APIs (AWS Builders' Library) — https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/ — fetched 2026-10-31 (AWS Builders' Library)
[3] Mercari PRR concept — Graceful degradation — https://github.com/mercari/production-readiness-checklist/blob/master/docs/concepts/graceful-degradation.md — fetched 2026-10-31 (repo master)
[4] Nuxt 4.x — Data Fetching — https://nuxt.com/docs/4.x/getting-started/data-fetching — fetched 2026-10-31 (Nuxt 4.x docs)
[5] Zod — Defining schemas — https://zod.dev/api — fetched 2026-10-31 (zod v4.6 docs)
[6] 10 Usability Heuristics for User Interface Design (NN/g) — https://www.nngroup.com/articles/ten-usability-heuristics/ — fetched 2026-10-31 (last reviewed 2024-01-30)
[7] Designing Empty States in Complex Applications: 3 Guidelines (NN/g) — https://www.nngroup.com/articles/empty-state-interface-design/ — fetched 2026-10-31 (2021-09-19)
[8] Indicators, Validations, and Notifications: Pick the Correct Communication Option (NN/g) — https://www.nngroup.com/articles/indicators-validations-notifications/ — fetched 2026-10-31 (2024-01-17)
[9] 10 Usability Heuristics Applied to Video Games (NN/g) — https://www.nngroup.com/articles/usability-heuristics-applied-video-games/ — fetched 2026-10-31 (2019-05-19)
[10] Game Accessibility Guidelines — Full list — https://gameaccessibilityguidelines.com/full-list/ — fetched 2026-10-31 (accessed 2026-10-31)
