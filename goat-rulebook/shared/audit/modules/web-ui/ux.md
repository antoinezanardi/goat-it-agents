# UX — web-ui module

## Heuristics

- **[UX-NO-SILENT-ASYNC-ACTION] Async actions are never silent** — Every fetch, mutation or restart renders a pending indication within 1 s of the trigger, then renders its success, empty/end or error outcome when the operation settles, and no wait state is unlabelled.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [1], [2], [3], project: @decision
- **[UX-DOMAIN-LANGUAGE-ONLY] Rendered copy uses domain language only** — Rendered UI copy uses the documented product vocabulary, and no API, HTTP or storage term appears as user copy.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [1], [2], project: @decision
- **[UX-SAME-ACTION-SAME-PRESENTATION] The same action keeps one presentation** — The same intent keeps one label, variant and relative placement across every screen, overlay and locale.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [1], [2]
- **[UX-ERROR-PREVENTION-BEFORE-APPLY] Errors are prevented before apply** — Input combinations that cannot produce a result are prevented or explained before they are applied, and a change that discards a draft asks before losing it.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [1], [2], [4]

## State coverage

- **[UX-COMPLETE-ASYNC-STATE-MATRIX] Async surfaces cover the full state matrix** — Each async surface renders mutually exclusive idle, loading, empty, error, partial and success/end states.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [5], [6], [7], project: @decision
- **[UX-NO-CATCH-ALL-TERMINAL-FALLBACK] Unknown states never fall through to a terminal screen** — Every known view state is mapped explicitly, and an unknown state renders a visible failure or development warning instead of falling through to a terminal screen.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [5], [7]
- **[UX-SUCCESS-ONLY-AFTER-SUCCESS] Success feedback follows success only** — A success toast or success state appears only after the awaited operation resolves successfully, and a failed or malformed response never produces success feedback.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [1], [7]
- **[UX-EMPTY-STATE-EXPLAINS-AND-ACTS] Empty states explain and act** — Every empty state names its cause and offers one primary next action, and no blank panel or read-only dead end is rendered.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [5]
- **[UX-PARTIAL-RESULTS-PRESERVED] Partial results are preserved on failure** — When a later page, translation or secondary fetch fails, already loaded content stays visible and the failure is shown inline with a retry action instead of wiping the screen to a full error state.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [5], [6]

## Feedback and response times

- **[UX-PRESS-FEEDBACK-WITHIN-100MS] Press feedback appears within 100 ms** — Every interactive control visibly changes its pressed state within 100 ms of pointer-down or key-down, before any network response resolves.
  Evidence: `runtime` · Diff: ✗ · Severity: low · Src: [3], [8]
- **[UX-LOADING-INDICATOR-THRESHOLDS] Loading indicators follow response-time thresholds** — Operations under 0.1 s show no spinner, operations over 1 s show an indicator that names the task once they pass the documented labelling threshold, and a spinner or skeleton appears only after the documented delay and never for cached or already-prefetched content.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [6], [3], project: @decision
- **[UX-LONG-OPERATION-PROGRESS-AND-EXIT] Long operations show progress and an exit** — An operation that can exceed 10 s, including when the upstream timeout is reachable, shows step or percent progress and a signposted cancel or skip, and never leaves an indefinite spinner.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [6], [3], project: @decision
- **[UX-TOAST-DURATION-BY-OUTCOME] Toast duration follows the outcome** — Passive success and info toasts auto-dismiss within the documented duration range, the global toaster duration lies within that range, and action-required or blocking messages persist or move to an inline or error surface.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [7], [9], project: @decision
- **[UX-TOAST-STACK-BOUNDED-DEDUPLICATED] The toast stack is bounded and deduplicated** — The toast stack has an explicitly configured maximum and repeat-prone toasts carry stable ids, so a repeated failure replaces or pulses the existing toast instead of growing an unbounded stack.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [9]
- **[UX-TOAST-CHANNEL-SEMANTICS] Toast channels carry the right semantics** — Results of a user action are announced on the foreground channel and background work on the background channel, while blocking failures use a full error state or modal and non-blocking failures use inline, banner or toast feedback.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [7], [9]
- **[UX-OPTIMISTIC-UI-RECONCILED] Optimistic UI is reconciled on failure** — Every optimistic change rolls back and shows a localized error when the awaited operation fails, so the rendered UI always matches the persisted state.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [1], [7], project: @decision

## Error UX

- **[UX-PLAIN-SPECIFIC-CONSTRUCTIVE-COPY] Error copy is plain, specific and constructive** — Error and empty copy states the failed action, the cause when known and a concrete remedy, avoids blaming or joking wording, and never presents a generic placeholder, a raw status code or a bare unknown-error text as the primary message.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [10]
- **[UX-ERROR-NEAR-ITS-SOURCE] Errors appear near their source** — Field or card failures render inline next to the affected control, and global failures appear in a top-level status region or full state, not only in a distant toast.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [10]
- **[UX-PRESERVE-INPUT-AND-CONTEXT] Failures preserve input and context** — A failure keeps filters, settings, draft values, scroll position and the current position, and Retry continues from that context instead of restarting the flow.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [10]
- **[UX-ERROR-TAXONOMY-COPY] Error copy follows the documented taxonomy** — Distinct copy branches exist for offline, invalid request, rate limit, upstream error or timeout and unknown failures, and an unrecognized failure falls back to localized copy after one log.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [10], [7], project: @decision
- **[UX-SECONDARY-SURFACE-ERRORS-RECOVERABLE] Secondary surface errors are recoverable** — When a secondary content surface fails to load, it renders an inline localized error with a retry action, never a generic sentence or an empty panel.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [10], [5], project: @decision

## User control and freedom

- **[UX-ESCAPE-CLOSES-TOP-LAYER] Escape closes only the top layer** — Stacked overlays close one layer per Escape or outside click, non-destructive overlays close consistently through the close control, Cancel and outside click, and a destructive confirmation keeps its explicit decision buttons.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [1], [11]
- **[UX-BROWSER-BACK-PREDICTABLE] Browser Back is predictable** — Back returns to the previous page once, and Back from a deep-linked page or an open overlay returns to the prior route or closes the overlay without a history trap.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [1], [12]
- **[UX-SCROLL-POSITION-RESTORED] Scroll position is restored** — Closing an overlay or returning from another page restores the previous scroll position and keeps the control that opened it in view.
  Evidence: `runtime` · Diff: ✗ · Severity: low · Src: [1], [13]
- **[UX-UNDO-BEFORE-CONFIRM] Reversible changes apply with an undo path** — Reversible filter and settings changes apply immediately with an undo path, and modal confirmation is reserved for irreversible loss.
  Evidence: `runtime` · Diff: ✗ · Severity: low · Src: [4]
- **[UX-CONFIRMATION-NAMES-CONSEQUENCE] Confirmations name the consequence** — A confirmation names the consequence, labels its buttons with decision verbs instead of generic OK/Yes, offers Cancel or close, and binds no default affirmative action to Enter.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [4]
- **[UX-NO-DEAD-ENDS] Terminal states have no dead end** — Every terminal state shows both a primary recovery action and a secondary help or home route, so the user can always leave without retrying blindly.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [1], [5]
- **[UX-LONG-OVERLAYS-SCROLL-INTERNALLY] Long overlays scroll internally** — When overlay content exceeds the viewport, the body scrolls internally while the close control and primary action stay reachable.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [11]

## Design-system consistency

- **[UX-TOKENS-ONLY] Components use design tokens only** — Components and pages use the documented semantic tokens or configured component-library colours, and no raw colour literal and no palette utility class appears outside token and config definitions.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [14], project: @decision
- **[UX-SEMANTIC-COLOUR-ROLES] Semantic colour roles keep one meaning** — Statuses use the documented primary, success, warning, error and info roles consistently, and no view reassigns a role's conventional meaning.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [14], project: @decision
- **[UX-SYSTEM-COMPONENTS-AND-VARIANTS] System components and variants are reused** — Buttons, modals, toasts, selects and tabs use design-system components with the configured variants, and no one-off native control with divergent styling duplicates an existing component.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [1], [14]
- **[UX-ICON-SEMANTICS-STABLE] Icon semantics are stable** — The same action keeps one icon everywhere, and no action swaps icons between views or locales.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [14]
- **[UX-CONSISTENT-COMPONENT-STATES] Component states are consistent** — Disabled, loading, selected and error states look and behave identically for the same component type across every screen, and each view exposes a single primary action.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [1], [14]
- **[UX-POINTER-CURSOR-ON-CONTROLS] Enabled controls show a pointer cursor** — Enabled buttons and elements with a button role show a pointer cursor.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [14]
- **[UX-THEME-OVERRIDES-CENTRALIZED] Theme overrides are centralized** — Component theme overrides are defined in the documented central theme layer, and component usages pass only documented per-instance properties.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [14], project: @decision

## Responsive and touch

- **[UX-BREAKPOINT-SWEEP] Layouts hold across the documented breakpoints** — At each documented breakpoint width, every primary screen shows no overlap and keeps navigation, content and actions operable.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [15], [16], project: @decision
- **[UX-VIRTUAL-KEYBOARD-HANDLING] Virtual keyboards keep inputs reachable** — Every text input declares the input type and input mode matching its expected content and keeps the focused field and its visible results reachable above the virtual keyboard in portrait and landscape.
  Evidence: `runtime` · Diff: ✗ · Severity: low · Src: [17], [15]

## Motion

- **[UX-ENTER-EXIT-ASYMMETRY-AND-EASING] Motion follows duration bands and easing** — Motion timing follows the documented bands with nothing above 500 ms, enters last slightly longer than exits, entry uses ease-out and exit ease-in, and no full-screen movement is linear.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [8], project: @decision
- **[UX-MOTION-NEVER-BLOCKS-STATE] Motion never blocks state** — Animation completion is never the only gate for navigation, a timeout fallback settles the transition, and input is never locked for more than 500 ms.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [8]
- **[UX-NO-AUTO-FORWARDING-OR-SCROLL-JACKING] No auto-forwarding or scroll-jacking** — No screen auto-advances content, hijacks scroll or plays sudden full-screen movement, and every large motion is triggered by a user action.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [8], [13]
- **[UX-MOTION-TOKENS-CENTRALIZED] Motion durations and easings are shared tokens** — Motion durations and easing curves are defined once as shared tokens and consumed by every transition, with no per-component duration or easing literal.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [8], project: @decision

## Readability

- **[UX-BODY-TEXT-AT-LEAST-16PX] Body text is at least 16 px** — Body and primary content text renders at least 1 rem at default zoom, supporting text at least the documented minimum size, and no essential information exists only in supporting text.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [18], [13], project: @decision
- **[UX-SCANNABLE-TEXT-HIERARCHY] Long content is scannable** — Long content uses short paragraphs and labelled sections, the documented line-length range, a unitless line-height at or above the documented minimum, left-aligned body copy, and no all-caps body text beyond a short label.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [18], project: @decision

## Microcopy

- **[UX-ACTION-LABELS-DESCRIBE-ACTION] Action labels describe the action** — Action labels describe the action in every locale, verb-first where the locale grammar allows, and OK or Yes never label a consequential action.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [1], [10]
- **[UX-TOASTS-NAME-COMPLETED-ACTION] Toasts name the completed action** — A toast's title and description together name what happened, and a generic success or error title never stands alone.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [10], [7]
- **[UX-LOADING-LABELS-NAME-TASK] Loading labels name the task** — Loading indicators name the operation or provide an equivalent text label, and a bare spinner never stands alone.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [6], [7]

## Perceived performance

- **[UX-INSTANT-ROUTE-FEEDBACK] Route changes give instant feedback** — Route changes render feedback before the network resolves, and the previous screen stays visible until the next one is ready.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [3], [8]

## Laws of UX

- **[UX-CHOICE-OVERLOAD-GUARD] Long option lists guard against choice overload** — A long option list stays manageable through search or grouping, shows the current selection count and offers an explicit reset, so it never becomes an ungrouped wall of options.
  Evidence: `runtime` · Diff: ✗ · Severity: low · Src: [19]
- **[UX-USABILITY-TEST-PROTOCOL] A usability evaluation protocol is documented and run** — The decision doc defines a usability evaluation protocol for the core user journeys (tasks, evaluation against the documented heuristics, recorded outcomes and findings), run at the documented cadence.
  Evidence: `manual` · Diff: ✗ · Severity: low · Src: [1], [2], project: @decision

## Sources

[1] 10 Usability Heuristics for User Interface Design — https://www.nngroup.com/articles/ten-usability-heuristics/ — fetched 2026-10-31 (last reviewed 2024-01-30)
[2] 10 Usability Heuristics Applied to Video Games — https://www.nngroup.com/articles/usability-heuristics-applied-video-games/ — fetched 2026-10-31 (2019-05-19)
[3] Response Times: The 3 Important Limits — https://www.nngroup.com/articles/response-times-3-important-limits/ — fetched 2026-10-31 (updated 2014, orig. 1993)
[4] Confirmation Dialogs Can Prevent User Errors — If Not Overused — https://www.nngroup.com/articles/confirmation-dialog/ — fetched 2026-10-31 (last reviewed 2026-08-07)
[5] Designing Empty States in Complex Applications: 3 Guidelines — https://www.nngroup.com/articles/empty-state-interface-design/ — fetched 2026-10-31 (2021-09-19)
[6] Progress Indicators Make a Slow System Less Insufferable — https://www.nngroup.com/articles/progress-indicators/ — fetched 2026-10-31 (2014-10-26)
[7] Indicators, Validations, and Notifications: Pick the Correct Communication Option — https://www.nngroup.com/articles/indicators-validations-notifications/ — fetched 2026-10-31 (2024-01-17)
[8] Executing UX Animations: Duration and Motion Characteristics — https://www.nngroup.com/articles/animation-duration/ — fetched 2026-10-31 (2020-02-09)
[9] Nuxt UI Toast — https://ui.nuxt.com/docs/components/toast — fetched 2026-10-31 (library @nuxt/ui 4.12)
[10] Error-Message Guidelines — https://www.nngroup.com/articles/error-message-guidelines/ — fetched 2026-10-31 (2023-05-14)
[11] Nuxt UI Modal — https://ui.nuxt.com/docs/components/modal — fetched 2026-10-31 (library @nuxt/ui 4.12)
[12] Jakob's Law — https://lawsofux.com/jakobs-law/ — fetched 2026-10-31 (accessed 2026-10-31)
[13] Apple Human Interface Guidelines — Accessibility — https://developer.apple.com/design/human-interface-guidelines/accessibility.md — fetched 2026-10-31 (2026, change log 2025-06-09)
[14] Nuxt UI Design System — https://ui.nuxt.com/docs/getting-started/theme — fetched 2026-10-31 (library @nuxt/ui 4.12)
[15] web.dev Learn Responsive Design — Interaction — https://web.dev/learn/design/interaction — fetched 2026-10-31 (updated 2021-12-23)
[16] web.dev Learn Responsive Design — Screen configurations — https://web.dev/learn/design/screen-configurations — fetched 2026-10-31 (updated 2021-12-23)
[17] Game Accessibility Guidelines — Full list — https://gameaccessibilityguidelines.com/full-list/ — fetched 2026-10-31 (accessed 2026-10-31)
[18] web.dev Learn Responsive Design — Typography — https://web.dev/learn/design/typography — fetched 2026-10-31 (updated 2021-12-09)
[19] Choice Overload — https://lawsofux.com/choice-overload/ — fetched 2026-10-31 (accessed 2026-10-31)
