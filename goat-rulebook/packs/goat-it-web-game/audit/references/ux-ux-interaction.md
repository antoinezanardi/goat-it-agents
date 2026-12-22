# UX — UX & interaction quality

Interaction quality of the Goat It web game: the heuristic gates that keep every async action observable, the loading/empty/error/partial/offline/terminal state matrix, feedback and response-time thresholds, error-message UX, user control across overlays and navigation, design-system consistency (semantic tokens, component variants, pointer cursor), responsive behaviour on small viewports, motion duration and easing, readability, onboarding and discoverability, microcopy, perceived performance, and the Laws of UX as concrete checks. Criteria state outcomes that survive product growth: they name no single component, screen or feature as the only acceptable implementation. Contrast, reduced-motion implementation and WCAG target-size conformance are audited under A11Y; this file audits the interaction decisions those mechanics serve.

The professional bar is observable, recoverable and consistent interaction, backed by published usability heuristics.

**Decision doc:** `docs/ux.md` (section `## GOAT audit decisions`; scope: game vocabulary, state matrix surfaces, toast policy, design tokens and colour roles, supported viewport sweep, motion bands). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** contrast, reduced motion, WCAG target size, touch comfort and focus mechanics → A11Y · terminology across locales, register, plurals and raw translation keys → I18N · Core Web Vitals metrics and bundle weight → PERF · game state-machine correctness and terminal-state derivation → LOGIC · safe-area insets and hover-capability CSS gating → PWA · retry policy and error status mapping → REL · consent and stored personal data → PRIV

## Contents

- [1. Heuristics](#1-heuristics)
- [2. State coverage](#2-state-coverage)
- [3. Responsive and touch](#3-responsive-and-touch)
- [4. Onboarding and discoverability](#4-onboarding-and-discoverability)
- [5. Laws of UX](#5-laws-of-ux)
- [Sources](#sources)

## 1. Heuristics

- **[UX-MINIMALIST-QUESTION-CARD] The question card is minimalist** — The question card leads with the statement and the answer, and secondary context is progressively disclosed so it never competes with the primary content.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/components/domain/game/GameQuestionCard/**`, `app/components/domain/game/GamePlaying/**` · Src: [1], [2]

## 2. State coverage

- **[UX-OFFLINE-DISTINCT-STATE] Offline is a distinct state** — Offline renders the global connectivity status indicator plus offline-specific copy and a retry action, and never the generic server-error or empty-results screen.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/App.vue`, `app/components/shared/ui/OfflineStatusIndicator/**`, `app/composables/ui/useConnectivityStatus/**`, `app/i18n/locales/*/errors.json`, `app/i18n/locales/fr/offline.json` · Src: [3], [4], project: docs/pwa.md §4

## 3. Responsive and touch

- **[UX-SHORT-VIEWPORT-GAME-LAYOUT] The game layout fits short viewports** — On a short mobile viewport the game card and both navigation controls stay reachable without vertical clipping, heights derive from the dynamic viewport rather than the static viewport unit, and the action bar does not consume the card's visible area.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/pages/(game)/game/**`, `app/components/domain/game/GamePlaying/**`, `app/components/domain/game/GameQuestionCard/**` · Src: [7], [8]
- **[UX-BREAKPOINT-SWEEP-NAMED-REGIONS] The named regions stay operable at each breakpoint** — At each documented breakpoint width, every primary screen shows no overlap and keeps navigation, sidebar, content card, action bar and footer operable.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [7], [8], project: docs/ux.md

## 4. Onboarding and discoverability

- **[UX-ONE-DOMINANT-START-ACTION] One dominant start action** — The home page shows one dominant start call to action above the fold at the 320 px reference viewport, and starting a game never requires opening a menu or choosing a mode first.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [2], [6], project: docs/ux.md

## 5. Laws of UX

- **[UX-HICKS-LAW] Decision sets stay small (Hick's Law)** — The start screen limits the initial decision set to starting play plus secondary help and settings, and the filters surface discloses option groups progressively instead of presenting every option at once.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/pages/index/**`, `app/components/domain/home/**`, `app/components/domain/game/GameQuestionsFiltersModalContent/**` · Src: [5]

## Sources

[1] 10 Usability Heuristics for User Interface Design — https://www.nngroup.com/articles/ten-usability-heuristics/ — fetched 2026-10-31 (last reviewed 2024-01-30)
[2] 10 Usability Heuristics Applied to Video Games — https://www.nngroup.com/articles/usability-heuristics-applied-video-games/ — fetched 2026-10-31 (2019-05-19)
[3] Designing Empty States in Complex Applications: 3 Guidelines — https://www.nngroup.com/articles/empty-state-interface-design/ — fetched 2026-10-31 (2021-09-19)
[4] Indicators, Validations, and Notifications: Pick the Correct Communication Option — https://www.nngroup.com/articles/indicators-validations-notifications/ — fetched 2026-10-31 (2024-01-17)
[5] Hick's Law — https://lawsofux.com/hicks-law/ — fetched 2026-10-31 (accessed 2026-10-31)
[6] Game Accessibility Guidelines — Full list — https://gameaccessibilityguidelines.com/full-list/ — fetched 2026-10-31 (accessed 2026-10-31)
[7] web.dev Learn Responsive Design — Interaction — https://web.dev/learn/design/interaction — fetched 2026-10-31 (updated 2021-12-23)
[8] web.dev Learn Responsive Design — Screen configurations — https://web.dev/learn/design/screen-configurations — fetched 2026-10-31 (updated 2021-12-23)
