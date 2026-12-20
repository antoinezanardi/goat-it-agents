# UX — UX & interaction quality

Interaction quality of the Goat It web game: the heuristic gates that keep every async action observable, the loading/empty/error/partial/offline/terminal state matrix, feedback and response-time thresholds, error-message UX, user control across overlays and navigation, design-system consistency (semantic tokens, component variants, pointer cursor), responsive and touch comfort on small viewports, motion duration and easing, readability, onboarding and discoverability, microcopy, perceived performance, and the Laws of UX as concrete checks. Criteria state outcomes that survive product growth: they name no single component, screen or feature as the only acceptable implementation. Contrast, reduced-motion implementation and WCAG target-size conformance are audited under A11Y; this file audits the interaction decisions those mechanics serve.

The professional bar is observable, recoverable and consistent interaction, backed by published usability heuristics. Platinum aims (`Target: reach`) go beyond that bar (a documented usability-test protocol and centralized motion tokens) and are reported separately from the conformance checks.

**Decision doc:** `docs/ux.md` (planned new doc, section `## GOAT audit decisions`; scope: game vocabulary, state matrix surfaces, toast policy, design tokens and colour roles, supported viewport sweep, motion bands). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** contrast, reduced motion, WCAG target size and focus mechanics → A11Y · terminology across locales, register, plurals and raw translation keys → I18N · Core Web Vitals metrics and bundle weight → PERF · game state-machine correctness and terminal-state derivation → LOGIC · safe-area insets and hover-capability CSS gating → PWA · retry policy and error status mapping → REL · consent and stored personal data → PRIV

## Contents

- [1. Heuristics](#1-heuristics)
- [2. State coverage](#2-state-coverage)
- [3. Feedback and response times](#3-feedback-and-response-times)
- [4. Error UX](#4-error-ux)
- [5. User control and freedom](#5-user-control-and-freedom)
- [6. Design-system consistency](#6-design-system-consistency)
- [7. Responsive and touch](#7-responsive-and-touch)
- [8. Motion](#8-motion)
- [9. Readability](#9-readability)
- [10. Onboarding and discoverability](#10-onboarding-and-discoverability)
- [11. Microcopy](#11-microcopy)
- [12. Perceived performance](#12-perceived-performance)
- [13. Laws of UX](#13-laws-of-ux)
- [14. Platinum aims](#14-platinum-aims)
- [Sources](#sources)

## 1. Heuristics

- **[UX-NO-SILENT-ASYNC-ACTION] Async actions are never silent** — Every fetch, mutation and restart renders a pending indication, then a success, empty/end or error outcome, within 1 s of the trigger, and no wait state is unlabelled.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [1], [2], [6], project: docs/ux.md
- **[UX-DOMAIN-LANGUAGE-ONLY] Rendered copy uses domain language only** — Rendered UI copy uses the documented game vocabulary, and no API, HTTP or storage term appears as user copy.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/i18n/locales/fr/**`, `app/components/domain/game/**` · Src: [1], [2], project: docs/ux.md
- **[UX-SAME-ACTION-SAME-PRESENTATION] The same action keeps one presentation** — The same intent keeps one label, variant and relative placement across every screen, overlay and locale.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/i18n/locales/fr/**`, `app/components/domain/**`, `app/utils/ui/**` · Src: [1], [2]
- **[UX-ERROR-PREVENTION-BEFORE-APPLY] Errors are prevented before apply** — Filter combinations that cannot return a question are prevented or explained before they are applied, and a change that discards a draft asks before losing it.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [1], [2], [7]
- **[UX-MINIMALIST-QUESTION-CARD] The question card is minimalist** — The question card leads with the statement and the answer, and secondary context is progressively disclosed so it never competes with the primary content.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/components/domain/game/GameQuestionCard/**`, `app/components/domain/game/GamePlaying/**` · Src: [1], [2]

## 2. State coverage

- **[UX-COMPLETE-ASYNC-STATE-MATRIX] Async surfaces cover the full state matrix** — Each async surface renders mutually exclusive idle, loading, empty, error, partial and success/end states, and no catch-all branch substitutes a terminal screen for an unhandled state.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [4], [5], [8], project: docs/ux.md
- **[UX-NO-CATCH-ALL-TERMINAL-FALLBACK] Unknown states never fall through to a terminal screen** — Every known game state is mapped explicitly by the game state renderer, and an unknown state renders a visible failure or development warning instead of falling through to the terminal screen.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/components/domain/game/GameStateRenderer/**`, `app/composables/domain/useGame/**` · Src: [4], [8]
- **[UX-SUCCESS-ONLY-AFTER-SUCCESS] Success feedback follows success only** — A success toast or success state appears only after the awaited operation resolves successfully, and a failed or malformed response never produces success feedback.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [1], [8]
- **[UX-EMPTY-STATE-EXPLAINS-AND-ACTS] Empty states explain and act** — Every empty state names its cause and offers one primary next action, and no blank panel or read-only dead end is rendered.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [4]
- **[UX-PARTIAL-RESULTS-PRESERVED] Partial results are preserved on failure** — When a later page, translation or secondary fetch fails, already loaded content stays visible and the failure is shown inline with a retry action instead of wiping the screen to a full error state.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [4], [5]
- **[UX-OFFLINE-DISTINCT-STATE] Offline is a distinct state** — Offline renders the global connectivity status indicator plus offline-specific copy and a retry action, and never the generic server-error or empty-results screen.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/App.vue`, `app/components/shared/ui/OfflineStatusIndicator/**`, `app/composables/ui/useConnectivityStatus/**`, `app/i18n/locales/*/errors.json`, `app/i18n/locales/fr/offline.json` · Src: [4], [8], project: docs/pwa.md §4

## 3. Feedback and response times

- **[UX-PRESS-FEEDBACK-WITHIN-100MS] Press feedback appears within 100 ms** — Every interactive control visibly changes its pressed state within 100 ms of pointer-down or key-down, before any network response resolves.
  Evidence: `runtime` · Diff: ✗ · Severity: low · Src: [6], [9]
- **[UX-LOADING-INDICATOR-THRESHOLDS] Loading indicators follow response-time thresholds** — Operations under 0.1 s show no spinner, operations over 1 s show an indicator that names the task once they pass the documented labelling threshold, and a spinner or skeleton appears only after the documented delay and never for cached or already-prefetched content.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [5], [6], project: docs/ux.md
- **[UX-LONG-OPERATION-PROGRESS-AND-EXIT] Long operations show progress and an exit** — An operation that can exceed 10 s, including when the upstream timeout is reachable, shows step or percent progress and a signposted cancel or skip, and never leaves an indefinite spinner.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [5], [6], project: docs/security.md
- **[UX-TOAST-DURATION-BY-OUTCOME] Toast duration follows the outcome** — Passive success and info toasts auto-dismiss within the documented duration range, the global toaster duration lies within that range, and action-required or blocking messages persist or move to an inline or error surface (verified: @nuxt/ui 4.12).
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/app.constants.ts`, `app/composables/ui/useAppToast/**`, `app/composables/domain/useGameTutorialInvitation/**`, `app/composables/domain/useChangelog/**` · Src: [8], [23], project: docs/ux.md
- **[UX-TOAST-STACK-BOUNDED-DEDUPLICATED] The toast stack is bounded and deduplicated** — The toast stack has an explicitly configured maximum and repeat-prone toasts carry stable ids, so a repeated failure replaces or pulses the existing toast instead of growing an unbounded stack (verified: @nuxt/ui 4.12).
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/App.vue`, `app/app.constants.ts`, `app/composables/domain/useGoatItApiErrorToast/**` · Src: [23]
- **[UX-TOAST-CHANNEL-SEMANTICS] Toast channels carry the right semantics** — Results of a user action use the foreground channel and background work uses the background channel, while blocking failures use a full error state or modal and non-blocking failures use inline, banner or toast feedback (verified: @nuxt/ui 4.12).
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/composables/ui/useAppToast/**`, `app/composables/domain/useChangelog/**`, `app/composables/ui/useLocaleSuggestion/**` · Src: [8], [23]
- **[UX-OPTIMISTIC-UI-RECONCILED] Optimistic UI is reconciled on failure** — Every optimistic settings, filter or tutorial change rolls back and shows a localized error when the awaited operation fails, so the rendered UI always matches the persisted state.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [1], [8], project: docs/architecture.md §4.2

## 4. Error UX

- **[UX-PLAIN-SPECIFIC-CONSTRUCTIVE-COPY] Error copy is plain, specific and constructive** — Error and empty copy states the failed action, the cause when known and a concrete remedy, avoids blaming or joking wording, and never presents a generic placeholder, a raw status code or a bare unknown-error text as the primary message.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/i18n/locales/fr/errors.json`, `app/i18n/locales/fr/game.json`, `app/components/domain/game/**` · Src: [3]
- **[UX-ERROR-NEAR-ITS-SOURCE] Errors appear near their source** — Field or card failures render inline next to the affected control, and global failures appear in a top-level status region or full state, not only in a distant toast.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [3]
- **[UX-PRESERVE-INPUT-AND-CONTEXT] Failures preserve input and context** — A failure keeps filters, settings, draft values, scroll position and the current question position, and Retry continues from that context instead of restarting the flow.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [3]
- **[UX-ERROR-TAXONOMY-COPY] Error copy follows the documented taxonomy** — Distinct copy branches exist for offline, invalid request, rate limit, upstream error or timeout and unknown failures, and an unrecognized failure falls back to localized copy after one log.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [3], [8], project: docs/security.md
- **[UX-SECONDARY-SURFACE-ERRORS-RECOVERABLE] Secondary surface errors are recoverable** — When a secondary content surface fails to load, it renders an inline localized error with a retry action, never a generic sentence or an empty panel.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [3], [4], project: docs/ux.md

## 5. User control and freedom

- **[UX-ESCAPE-CLOSES-TOP-LAYER] Escape closes only the top layer** — Stacked overlays close one layer per Escape or outside click, non-destructive overlays close consistently through the close control, Cancel and outside click, and a destructive confirmation keeps its explicit decision buttons (verified: @nuxt/ui 4.12).
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [1], [24]
- **[UX-BROWSER-BACK-PREDICTABLE] Browser Back is predictable** — Back from the game returns to the previous page once, and Back from a deep-linked page or an open overlay returns to the prior route or closes the overlay without a history trap.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [1], [13]
- **[UX-SCROLL-POSITION-RESTORED] Scroll position is restored** — Closing an overlay or returning from another page restores the previous scroll position and keeps the control that opened it in view.
  Evidence: `runtime` · Diff: ✗ · Severity: low · Src: [1], [21]
- **[UX-UNDO-BEFORE-CONFIRM] Reversible changes apply with an undo path** — Reversible filter and settings changes apply immediately with an undo path, and modal confirmation is reserved for irreversible loss.
  Evidence: `runtime` · Diff: ✗ · Severity: low · Src: [7]
- **[UX-CONFIRMATION-NAMES-CONSEQUENCE] Confirmations name the consequence** — A confirmation names the consequence, labels its buttons with decision verbs instead of generic OK/Yes, offers Cancel or close, and binds no default affirmative action to Enter.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/shared/ui/modal/**`, `app/composables/domain/useGameLeaveConfirmation/**`, `app/i18n/locales/fr/game.json` · Src: [7]
- **[UX-NO-DEAD-ENDS] Terminal states have no dead end** — Every terminal state shows both a primary recovery action and a secondary help or home route, so the player can always leave without retrying blindly.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [1], [4]
- **[UX-LONG-OVERLAYS-SCROLL-INTERNALLY] Long overlays scroll internally** — When overlay content exceeds the viewport, the body scrolls internally while the close control and primary action stay reachable (verified: @nuxt/ui 4.12).
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [24]

## 6. Design-system consistency

- **[UX-TOKENS-ONLY] Components use design tokens only** — Components and pages use the documented semantic tokens or configured component-library colours, and no raw colour literal and no palette utility class appears outside token and config definitions.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/components/**/*.vue`, `app/pages/**/*.vue`, `app/assets/css/**`, `app/config/**`, `app/app.config.ts` · Src: [22], project: docs/ux.md
- **[UX-SEMANTIC-COLOUR-ROLES] Semantic colour roles keep one meaning** — Statuses use the documented primary, success, warning, error and info roles consistently, and no view reassigns a role's conventional meaning.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/app.config.ts`, `app/config/**`, `app/components/domain/game/**` · Src: [22], project: docs/ux.md
- **[UX-SYSTEM-COMPONENTS-AND-VARIANTS] System components and variants are reused** — Buttons, modals, toasts, selects and tabs use design-system components with the configured variants, and no one-off native control with divergent styling duplicates an existing component.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/components/**/*.vue`, `app/config/**` · Src: [1], [22]
- **[UX-ICON-SEMANTICS-STABLE] Icon semantics are stable** — The same action keeps one icon everywhere, and no action swaps icons between views or locales.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/domain/game/**`, `app/utils/ui/**` · Src: [22]
- **[UX-CONSISTENT-COMPONENT-STATES] Component states are consistent** — Disabled, loading, selected and error states look and behave identically for the same component type across every screen, and each view exposes a single primary action.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [1], [22]
- **[UX-POINTER-CURSOR-ON-CONTROLS] Enabled controls show a pointer cursor** — Enabled buttons and elements with a button role show a pointer cursor, because the CSS framework defaults buttons to the default cursor (verified: @nuxt/ui 4.12).
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/assets/css/main.css` · Src: [22]
- **[UX-THEME-OVERRIDES-CENTRALIZED] Theme overrides are centralized** — Component theme overrides live in the dedicated configuration modules composed once by the application configuration, and component files pass only documented per-instance props.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/app.config.ts`, `app/config/**` · Src: [22], project: docs/architecture.md §4.7

## 7. Responsive and touch

- **[UX-NO-OVERFLOW-AT-320PX] No horizontal overflow at 320 px** — At the 320 px reference viewport, the document width does not exceed the viewport width, no label or control is clipped, and every overlay and settings surface fits without horizontal scroll.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [17], [19], project: docs/ux.md
- **[UX-BREAKPOINT-SWEEP] Layouts hold across the documented breakpoints** — At each documented breakpoint width, every primary screen shows no overlap and keeps navigation, sidebar, content card, action bar and footer operable.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [17], [19], project: docs/ux.md
- **[UX-TOUCH-COMFORT-AT-44PX] Primary touch controls reach 44 px** — Primary touch controls reach at least 44×44 CSS px including padding where the layout allows.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/domain/home/**`, `app/components/domain/game/**`, `app/utils/ui/**` · Src: [21]
- **[UX-SHORT-VIEWPORT-GAME-LAYOUT] The game layout fits short viewports** — On a short mobile viewport the game card and both navigation controls stay reachable without vertical clipping, heights derive from the dynamic viewport rather than the static viewport unit, and the action bar does not consume the card's visible area.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/pages/(game)/game/**`, `app/components/domain/game/GamePlaying/**`, `app/components/domain/game/GameQuestionCard/**` · Src: [17], [19]
- **[UX-VIRTUAL-KEYBOARD-HANDLING] Virtual keyboards keep inputs reachable** — Every text input declares the input type and input mode matching its expected content and keeps the focused field and its visible results reachable above the virtual keyboard in portrait and landscape.
  Evidence: `runtime` · Diff: ✗ · Severity: low · Src: [16], [17]

## 8. Motion

- **[UX-ENTER-EXIT-ASYMMETRY-AND-EASING] Motion follows duration bands and easing** — Motion timing follows the documented bands with nothing above 500 ms, enters last slightly longer than exits, entry uses ease-out and exit ease-in, and no full-screen movement is linear.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/assets/css/transitions.css`, `app/components/shared/ui/OfflineStatusIndicator/**`, `app/components/domain/game/GameTutorial/**` · Src: [9], project: docs/ux.md
- **[UX-MOTION-NEVER-BLOCKS-STATE] Motion never blocks state** — Animation completion is never the only gate for navigation, a timeout fallback settles the transition, and input is never locked for more than 500 ms.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/domain/game/GamePlaying/**`, `app/composables/domain/useQuestionCardHighlight/**` · Src: [9]
- **[UX-NO-AUTO-FORWARDING-OR-SCROLL-JACKING] No auto-forwarding or scroll-jacking** — No screen auto-advances content, hijacks scroll or plays sudden full-screen movement, and every large motion is triggered by a user action.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/components/domain/game/**`, `app/pages/**/*.vue`, `app/assets/css/**` · Src: [9], [21]

## 9. Readability

- **[UX-BODY-TEXT-AT-LEAST-16PX] Body text is at least 16 px** — Body and question-card text renders at least 1 rem at default zoom, supporting text at least the documented minimum size, and no essential information exists only in supporting text.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [18], [21], project: docs/ux.md
- **[UX-SCANNABLE-TEXT-HIERARCHY] Long content is scannable** — Long content uses short paragraphs and labelled sections, the documented line-length range, a unitless line-height at or above the documented minimum, left-aligned body copy, and no all-caps body text beyond a short label.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/assets/css/docs.css`, `app/components/docs/**`, `app/components/domain/game/GameQuestionCard/**` · Src: [18], project: docs/ux.md

## 10. Onboarding and discoverability

- **[UX-ONE-DOMINANT-START-ACTION] One dominant start action** — The home page shows one dominant start call to action above the fold at the 320 px reference viewport, and starting a game never requires opening a menu or choosing a mode first.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [2], [16], project: docs/ux.md

## 11. Microcopy

- **[UX-ACTION-LABELS-DESCRIBE-ACTION] Action labels describe the action** — Action labels describe the action in every locale, verb-first where the locale grammar allows, and OK or Yes never label a consequential action.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/i18n/locales/fr/**`, `app/components/domain/**`, `app/components/shared/**` · Src: [1], [3]
- **[UX-TOASTS-NAME-COMPLETED-ACTION] Toasts name the completed action** — A toast's title and description together name what happened, and a generic success or error title never stands alone.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/composables/ui/useAppToast/**`, `app/composables/domain/useGameFiltersModal/**`, `app/composables/domain/useGoatItApiErrorToast/**` · Src: [3], [8]
- **[UX-LOADING-LABELS-NAME-TASK] Loading labels name the task** — Loading indicators name the operation or provide an equivalent text label, and a bare spinner never stands alone.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/components/domain/game/GameLoading/**`, `app/components/shared/ui/LoadingSpinner/**`, `app/i18n/locales/fr/game.json` · Src: [5], [8]

## 12. Perceived performance

- **[UX-INSTANT-ROUTE-FEEDBACK] Route changes give instant feedback** — Route changes render feedback before the network resolves, and the previous screen stays visible until the next one is ready.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [6], [9]

## 13. Laws of UX

- **[UX-HICKS-LAW] Decision sets stay small (Hick's Law)** — The start screen limits the initial decision set to starting play plus secondary help and settings, and the filters surface discloses option groups progressively instead of presenting every option at once.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/pages/index/**`, `app/components/domain/home/**`, `app/components/domain/game/GameQuestionsFiltersModalContent/**` · Src: [12]
- **[UX-CHOICE-OVERLOAD-GUARD] Long option lists guard against choice overload** — A long option list stays manageable through search or grouping, shows the current selection count and offers an explicit reset, so it never becomes an ungrouped wall of options.
  Evidence: `runtime` · Diff: ✗ · Severity: low · Src: [15]

## 14. Platinum aims

- **[UX-USABILITY-TEST-PROTOCOL] A usability evaluation protocol is documented and run** — The decision doc defines a usability evaluation protocol for the start-to-answer journey (tasks, evaluation against the documented heuristics, recorded outcomes and findings), run at the documented cadence.
  Evidence: `manual` · Diff: ✗ · Target: reach · Severity: low · Src: [1], [2], project: docs/ux.md
- **[UX-MOTION-TOKENS-CENTRALIZED] Motion durations and easings are shared tokens** — Motion durations and easing curves are defined once as shared tokens and consumed by every transition, with no per-component duration or easing literal.
  Evidence: `static` · Diff: ✓ · Target: reach · Severity: low · Look: `app/assets/css/transitions.css`, `app/assets/css/**` · Src: [9], project: docs/ux.md

## Sources

[1] 10 Usability Heuristics for User Interface Design — https://www.nngroup.com/articles/ten-usability-heuristics/ — fetched 2026-10-31 (last reviewed 2024-01-30)
[2] 10 Usability Heuristics Applied to Video Games — https://www.nngroup.com/articles/usability-heuristics-applied-video-games/ — fetched 2026-10-31 (2019-05-19)
[3] Error-Message Guidelines — https://www.nngroup.com/articles/error-message-guidelines/ — fetched 2026-10-31 (2023-05-14)
[4] Designing Empty States in Complex Applications: 3 Guidelines — https://www.nngroup.com/articles/empty-state-interface-design/ — fetched 2026-10-31 (2021-09-19)
[5] Progress Indicators Make a Slow System Less Insufferable — https://www.nngroup.com/articles/progress-indicators/ — fetched 2026-10-31 (2014-10-26)
[6] Response Times: The 3 Important Limits — https://www.nngroup.com/articles/response-times-3-important-limits/ — fetched 2026-10-31 (updated 2014, orig. 1993)
[7] Confirmation Dialogs Can Prevent User Errors — If Not Overused — https://www.nngroup.com/articles/confirmation-dialog/ — fetched 2026-10-31 (last reviewed 2026-08-07)
[8] Indicators, Validations, and Notifications: Pick the Correct Communication Option — https://www.nngroup.com/articles/indicators-validations-notifications/ — fetched 2026-10-31 (2024-01-17)
[9] Executing UX Animations: Duration and Motion Characteristics — https://www.nngroup.com/articles/animation-duration/ — fetched 2026-10-31 (2020-02-09)
[12] Hick's Law — https://lawsofux.com/hicks-law/ — fetched 2026-10-31 (accessed 2026-10-31)
[13] Jakob's Law — https://lawsofux.com/jakobs-law/ — fetched 2026-10-31 (accessed 2026-10-31)
[15] Choice Overload — https://lawsofux.com/choice-overload/ — fetched 2026-10-31 (accessed 2026-10-31)
[16] Game Accessibility Guidelines — Full list — https://gameaccessibilityguidelines.com/full-list/ — fetched 2026-10-31 (accessed 2026-10-31)
[17] web.dev Learn Responsive Design — Interaction — https://web.dev/learn/design/interaction — fetched 2026-10-31 (updated 2021-12-23)
[18] web.dev Learn Responsive Design — Typography — https://web.dev/learn/design/typography — fetched 2026-10-31 (updated 2021-12-09)
[19] web.dev Learn Responsive Design — Screen configurations — https://web.dev/learn/design/screen-configurations — fetched 2026-10-31 (updated 2021-12-23)
[21] Apple Human Interface Guidelines — Accessibility — https://developer.apple.com/design/human-interface-guidelines/accessibility.md — fetched 2026-10-31 (2026, change log 2025-06-09)
[22] Nuxt UI Design System — https://ui.nuxt.com/docs/getting-started/theme — fetched 2026-10-31 (library @nuxt/ui 4.12)
[23] Nuxt UI Toast — https://ui.nuxt.com/docs/components/toast — fetched 2026-10-31 (library @nuxt/ui 4.12)
[24] Nuxt UI Modal — https://ui.nuxt.com/docs/components/modal — fetched 2026-10-31 (library @nuxt/ui 4.12)
