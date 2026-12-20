# A11Y — Accessibility

Conformance of the Goat It web game with WCAG 2.2 level AA: automated accessibility scan coverage, document structure and semantics, keyboard operation and shortcuts, focus management across overlays, the tutorial and client-side navigation, ARIA widget patterns, status messages, form labelling, contrast, motion, reflow and zoom, pointer targets, content alternatives, and the accessibility statement and manual assistive-technology protocol. The UI component library provides focus trapping, ARIA wiring and keyboard support for its primitives, but every application-level composition (names, focus restoration, live regions, motion) is audited here.

The professional bar is conformance verified by automated scans plus a documented manual assistive-technology protocol, because automated rules prove only part of WCAG. Platinum aims (`Target: reach`) go beyond AA conformance (enhanced contrast and visual presentation of long-form text) and are reported separately from the conformance checks.

**Decision doc:** `docs/accessibility.md` (planned new doc, section `## GOAT audit decisions`; scope: WCAG target, axe rule set and recorded exclusions, manual assistive-technology protocol, accessibility statement). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** `lang` attributes and language of parts → I18N · hardcoded `aria-label`/`alt`/`title` strings → I18N · EAA and RGAA legal applicability → PRIV · touch-target size recommendation beyond WCAG, toast duration and timing hygiene, animation durations and easing → UX · page title uniqueness for search → SEO · cross-browser test matrix → TEST · CI required-check governance → CICD · manifest correctness → PWA

## Contents

- [1. Automated coverage](#1-automated-coverage)
- [2. Structure and semantics](#2-structure-and-semantics)
- [3. Keyboard](#3-keyboard)
- [4. Focus management](#4-focus-management)
- [5. ARIA patterns](#5-aria-patterns)
- [6. Status messages](#6-status-messages)
- [7. Forms](#7-forms)
- [8. Contrast and colour](#8-contrast-and-colour)
- [9. Motion](#9-motion)
- [10. Layout and zoom](#10-layout-and-zoom)
- [11. Pointer and touch](#11-pointer-and-touch)
- [12. Content](#12-content)
- [13. Statement and manual test protocol](#13-statement-and-manual-test-protocol)
- [14. Platinum aims](#14-platinum-aims)
- [Sources](#sources)

## 1. Automated coverage

- **[A11Y-AUTOMATED-SCAN-EVERY-ROUTE] Automated scan covers every route** — Every routed page, including the offline and error pages, has an accessibility scenario that asserts no automated accessibility issues in each supported view mode.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `tests/acceptance/features/**/*accessibility*.feature`, `app/pages/**` · Src: [4], [8], project: docs/accessibility.md
- **[A11Y-AUTOMATED-SCAN-EVERY-STATE] Automated scan covers every interactive state** — Every overlay is scanned while open, every guided tutorial step is scanned while shown, and every non-idle game state is scanned while visible.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `tests/acceptance/features/**/*accessibility*.feature` · Src: [4], [8], project: docs/accessibility.md
- **[A11Y-SCAN-DESKTOP-MOBILE-VIEWPORTS] Scans run at desktop and mobile viewports** — Every accessibility scenario runs at a desktop viewport and at a mobile viewport of the documented width.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/features/**/*accessibility*.feature`, `tests/acceptance/features/step-definitions/accessibility/**` · Src: [4], [8], project: docs/accessibility.md
- **[A11Y-SCAN-DOCUMENTED-RULE-SET] Scans apply the documented WCAG 2.2 AA rule set** — Automated scans apply the WCAG 2.2 AA tag set plus the best-practice rules, as declared in the decision doc.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `tests/acceptance/features/step-definitions/accessibility/**` · Src: [8], project: docs/accessibility.md
- **[A11Y-SCAN-TARGET-SIZE-ENABLED] Scans enable the target-size rule explicitly** — Scans enable the target-size rule explicitly, because the scanner ships WCAG 2.2 rules disabled by default and a tag filter alone does not prove they run (verified: axe-core 4.14).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `tests/acceptance/features/step-definitions/accessibility/**` · Src: [8], [2]
- **[A11Y-SCAN-INCOMPLETE-RESULTS-SURFACED] Scans surface incomplete results** — Scans report needs-review (`incomplete`) results in addition to violations, so each needs-review node reaches a human verdict.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/features/step-definitions/accessibility/**` · Src: [8]
- **[A11Y-SCAN-EXCLUSIONS-JUSTIFIED] Scan exclusions are narrow and justified** — Every scan exclusion, disabled rule or rule override targets a narrow selector and is recorded in the decision doc with rule id, success criterion, reason and revisit condition; no per-scenario silencing exists.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/features/step-definitions/accessibility/**` · Src: [8], project: docs/accessibility.md
- **[A11Y-SCAN-AFTER-SETTLE] Scans run after hydration and animations settle** — Each scan starts only after page load, font loading and all finite animations complete, and after the target state is open and visible, so entrance animations cannot produce false contrast or hidden-content results.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `tests/acceptance/features/step-definitions/accessibility/**` · Src: [16], [8]
- **[A11Y-SCAN-PORTALLED-CONTENT-IN-SCOPE] Scans include portalled content** — The scan context is the whole document, so teleported dialogs, slideovers, popovers, tooltips and toasts are analysed.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `tests/acceptance/features/step-definitions/accessibility/**` · Src: [8], [9]
- **[A11Y-SCANS-RUN-IN-CI] Accessibility scenarios run in CI** — No workflow or test profile excludes accessibility scenarios from the acceptance run executed on pull requests.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `.github/workflows/**`, `configs/cucumber/**` · Src: [4], [8]

## 2. Structure and semantics

- **[A11Y-LANDMARKS-COMPLETE-UNIQUE] Landmarks are complete and unique** — Every page has exactly one `main` landmark, at most one `banner` and one `contentinfo`, and all content sits inside a landmark (`landmark-one-main`, `landmark-no-duplicate-banner`, `landmark-no-duplicate-contentinfo`, `region` pass).
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [8], [1]
- **[A11Y-SINGLE-MAIN-ELEMENT] Only one component renders the main element** — No layout, page or component renders a second `main` element or `role="main"` next to the one supplied by the main-content component (verified: @nuxt/ui 4.12).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/App.vue`, `app/layouts/**`, `app/pages/**`, `app/components/**/*.vue` · Src: [27], [8]
- **[A11Y-ONE-DESCRIPTIVE-H1-PER-PAGE] Each page and state has one descriptive h1** — Each page and each game state renders exactly one `h1` that names the page or state rather than the brand alone, and heading levels never skip (`page-has-heading-one`, `heading-order`, 2.4.6).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/pages/**`, `app/components/**/*.vue` · Src: [8], [1]
- **[A11Y-SEMANTIC-LISTS-GROUPED-ITEMS] Grouped items use semantic lists** — Groups of like items are marked up as `ul` or `ol` with `li`, or follow a documented ARIA pattern, rather than sibling `div` elements (1.3.1).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/**/*.vue` · Src: [8], [1]
- **[A11Y-NATIVE-BUTTON-LINK-SEMANTICS] Buttons are buttons and links are links** — Navigation uses real links with an `href`, actions use real buttons, no click handler is attached to a non-interactive element, and no anchor lacks an `href`.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/**/*.vue` · Src: [5], [6], [1]
- **[A11Y-CURRENT-LOCATION-EXPOSED] Current location is exposed in navigation sets** — Every navigation set exposes the current-item state on exactly one item, with the value matching its kind (`page`, `location` or `step`).
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/components/docs/**`, `app/components/domain/game/GameTutorial/**` · Src: [6], [1]
- **[A11Y-DOM-ORDER-MATCHES-VISUAL] DOM order matches visual order** — Interactive content is not visually reordered by CSS in a way that changes the reading or tab sequence (1.3.2, 2.4.3).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.vue`, `app/assets/css/**` · Src: [1]

## 3. Keyboard

- **[A11Y-CORE-TASKS-KEYBOARD-ONLY] Every core task completes by keyboard only** — A keyboard-only browser run completes every core task of the documented task scripts, with the Tab sequence following the painted reading order (2.1.1, 2.4.3).
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [1], [4], project: docs/accessibility.md
- **[A11Y-NO-KEYBOARD-TRAP] No keyboard trap exists** — Tab and Shift+Tab leave every non-modal region, and Escape closes every dismissible overlay, sidebar and tutorial popover, returning to the page (2.1.2).
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [1], [9]
- **[A11Y-SHORTCUTS-IGNORE-TYPING-CONTEXT] Shortcuts never fire while typing** — Every registered keyboard shortcut either uses the library default of not triggering while an input is focused (verified: @nuxt/ui 4.12) or returns early during IME composition, so typing never submits, confirms or closes anything.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/components/**/*.vue`, `app/composables/**` · Src: [24], [12], [1]
- **[A11Y-KEY-HANDLERS-IGNORE-EDITABLE-TARGETS] Custom key handlers ignore editable targets** — Every raw key listener used for game navigation or the tutorial returns early for editable and combobox targets and during IME composition, through the shared editable-target helper.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/components/**/*.vue`, `app/composables/**`, `app/utils/core/element/**` · Src: [12], [1]
- **[A11Y-ARROW-KEYS-KEEP-TEXT-EDITING] Arrow keys keep text-editing behaviour** — With focus in a text field, select menu or multi-select, arrow keys move the caret or the option highlight and never change the question or tutorial step.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [12], [1]
- **[A11Y-CHARACTER-KEY-SHORTCUTS-CONFORM] Character-key shortcuts conform to 2.1.4** — Every single-character shortcut without a modifier can be turned off, can be remapped, or is active only while its component has focus; arrow keys and modifier combinations are out of scope (technique G217, failure F99).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/components/**/*.vue`, `app/composables/**` · Src: [1], [3], [19]
- **[A11Y-MODIFIER-SHORTCUT-FIRES-ONCE] A modifier shortcut fires once per press** — A modifier shortcut that triggers a primary action ignores key repeat or is blocked while that action is pending, so a held key triggers one submission (verified: @nuxt/ui 4.12).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/shared/ui/modal/**` · Src: [24], [19]
- **[A11Y-SHORTCUTS-DISCOVERABLE] Keyboard shortcuts are discoverable** — Every keyboard shortcut is shown next to its control or exposed with `aria-keyshortcuts` using a modifier-first value that matches the handler, and the hint is hidden when the shortcut is disabled.
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/components/shared/ui/modal/**` · Src: [19]
- **[A11Y-NO-POSITIVE-TABINDEX] No positive tabindex** — No element uses a `tabindex` greater than `0` (axe `tabindex`); focusability changes use `0` or `-1` only.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.vue` · Src: [8], [1]
- **[A11Y-FOCUS-INDICATOR-NEVER-REMOVED] Focus indicator is never removed** — No component class, theme override or stylesheet removes the focus outline without a visible `focus-visible` replacement (2.4.7).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/**/*.vue`, `app/config/**`, `app/assets/css/**`, `app/app.config.ts` · Src: [1], [4]
- **[A11Y-FOCUS-INDICATOR-VISIBLE-ALL-CONTROLS] Focus indicator is visible on every control type** — A computed-style or screenshot check shows a non-transparent focus indicator on every interactive control type, including the tutorial popover controls.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [1], [4]
- **[A11Y-FOCUS-NEVER-FULLY-OBSCURED] Focus is never fully obscured** — For every focus stop, the focused element is not entirely hidden behind sticky or overlaid content such as the sidebar toggle, headers, the toast stack, status indicators or the tutorial spotlight (2.4.11).
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [1], [2]
- **[A11Y-SKIP-LINK-TO-MAIN] A skip link reaches the main content** — Each layout renders a skip link as the first focusable element, visible on focus, that moves focus to the main-content target (2.4.1).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/App.vue`, `app/layouts/**` · Src: [1], [4], [5], [6]

## 4. Focus management

- **[A11Y-DIALOG-INITIAL-FOCUS-DELIBERATE] Dialog initial focus is deliberate** — On opening any dialog or the sidebar, `document.activeElement` is inside the overlay (the first control, or the title for long content), never `body`.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [9]
- **[A11Y-FOCUS-RETURNS-TO-INVOKER] Focus returns to the invoker** — Closing any overlay by any dismissal route returns focus to its trigger; when the trigger no longer exists, focus lands on a logical successor, never `body`.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [9]
- **[A11Y-BACKGROUND-INERT-WHILE-MODAL] Background is inert while a modal is open** — While a modal overlay is open, Tab never leaves it, the dialog has `aria-modal="true"` and outside content is inert or hidden with no `aria-hidden="true"` ancestor of the dialog (`aria-hidden-focus` passes); non-modal popovers and tooltips never carry `aria-modal`.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [9], [8]
- **[A11Y-OVERLAY-DISMISSAL-KEEPS-WORKING] Escape and outside-click dismissal keep working** — Overlays keep the library default of dismissal by Escape and outside click (verified: @nuxt/ui 4.12); any overlay that disables dismissal provides a visible keyboard-reachable close or cancel action and handles the prevented-close event.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/**/*.vue` · Src: [25], [26], [30]
- **[A11Y-ROUTE-ANNOUNCER-MOUNTED] A route announcer is mounted once** — A route announcer is mounted once at the application root, so client-side navigations announce the new page title.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/App.vue`, `app/layouts/**` · Src: [7], [6]
- **[A11Y-NAVIGATION-ANNOUNCED-MOVES-FOCUS] Navigation is announced and moves focus** — After each client-side navigation, the announcer text equals the new page title and the next Tab starts inside `main`, because focus was moved to `main` or the `h1`.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [6], [7]
- **[A11Y-FOCUS-SURVIVES-REACTIVE-RERENDER] Focus survives reactive re-renders** — Question navigation, filter application, setting toggles and locale switches never leave `document.activeElement === body`; focus stays on the same logical control or moves deliberately.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [5], [6]
- **[A11Y-GAME-STATE-SWAP-FOCUS] Game state swaps place focus** — When the game switches state, focus moves to the new state's heading or primary action whenever the previously focused element was removed.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [6]
- **[A11Y-TUTORIAL-STEP-FOCUS-MANAGEMENT] Tutorial manages focus per step** — Each tutorial popover has an accessible name equal to the step title, moves focus into the popover, exposes the step position, closes on Escape, and on finish or skip restores focus to the origin element or a logical successor.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [9], [1]

## 5. ARIA patterns

- **[A11Y-ICON-ONLY-CONTROLS-NAMED] Icon-only controls have an accessible name** — Every button or link rendered without visible text carries a translated accessible name that describes its action rather than its icon; the library button component adds no name by itself (verified: @nuxt/ui 4.12).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/**/*.vue` · Src: [23], [8], [1]
- **[A11Y-LABEL-IN-NAME] Accessible name contains the visible label** — When a control has both visible text and an `aria-label`, the accessible name contains the visible text (`label-content-name-mismatch`, 2.5.3).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/**/*.vue` · Src: [8], [1]
- **[A11Y-DIALOGS-HAVE-ACCESSIBLE-NAME] Dialogs have an accessible name** — Every modal and slideover sets a title, also when a custom content slot is used, because without one the library renders an empty visually hidden dialog title (verified: @nuxt/ui 4.12); `aria-dialog-name` passes.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/components/**/*.vue` · Src: [25], [26], [9], [8]
- **[A11Y-INTERACTIVE-POPOVERS-NAMED] Interactive popovers are named** — Every popover whose content contains controls passes an accessible name through its content props.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/domain/game/GameTutorial/**`, `app/components/domain/game/GameQuestionCard/**` · Src: [9], [8]
- **[A11Y-SELECT-MENU-WIDGETS-OPERABLE] Select and menu widgets are operable** — Every select and dropdown menu has an accessible name, opens with Enter, Space or ArrowDown, moves with arrows, and closes on Escape restoring focus to its trigger with `aria-expanded` in sync.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [10], [12]
- **[A11Y-MULTI-SELECT-SUPPORTED-PATTERN] Multi-select filters use a supported pattern** — Every multi-select filter is either a listbox with `aria-multiselectable="true"` and `aria-selected` options containing no interactive children, or native checkboxes in a group.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/components/domain/game/GameQuestionsFiltersModalContent/**`, `app/components/domain/game/GameSettingsModal/**` · Src: [11], [1]
- **[A11Y-COMBOBOX-ATTRIBUTES-VALID] Combobox search is valid** — Every search input with `role="combobox"` sets `aria-expanded`, `aria-controls`, `aria-autocomplete` and `aria-activedescendant`, never the legacy `aria-owns`, and Escape collapses the popup keeping focus in the input.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/**/*.vue` · Src: [12]
- **[A11Y-TABS-FOLLOW-APG-PATTERN] Tabs follow the tabs pattern** — Every tab set uses roving `tabindex`, `aria-selected`, `aria-controls`/`aria-labelledby` pairing, Left/Right/Home/End navigation, and a focusable panel when it has no focusable child.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [13]
- **[A11Y-TOOLTIP-NEVER-ONLY-NAME] Tooltip is never the only source of a name** — A tooltip trigger takes its accessible name from its own label or `aria-label`, and no essential information exists only in tooltip text, which touch users cannot reach.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/**/*.vue` · Src: [14], [1]
- **[A11Y-SWITCH-LABEL-STABLE] Switch label is stable** — Every switch exposes `role="switch"` with `aria-checked`, and its visible label does not change between on and off states.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/domain/game/GameSettingsModal/**` · Src: [15]
- **[A11Y-NO-NESTED-INTERACTIVE-ELEMENTS] No nested interactive elements** — No button, link or form control is nested inside another interactive element, and `nested-interactive` passes.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/**/*.vue` · Src: [8]
- **[A11Y-IDS-INSTANCE-UNIQUE-HYDRATION-STABLE] Ids are instance-unique and hydration-stable** — Ids referenced by `for`, `aria-labelledby`, `aria-describedby` or `aria-controls` in reusable components are generated per instance with the framework id helper, are stable across server and client renders, and are never counters, random values or hard-coded literals; `duplicate-id-aria` passes (verified: vue 3.5).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/**/*.vue` · Src: [5], [29], [8]

## 6. Status messages

- **[A11Y-TOASTS-ANNOUNCED-ONCE] Toasts are announced once** — With NVDA and VoiceOver, every toast is announced once while `document.activeElement` stays unchanged (4.1.3, 2.4.3).
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [1], [3], project: docs/accessibility.md
- **[A11Y-SEVERITY-MAPS-TO-POLITENESS] Message severity maps to politeness** — Error messages use `role="alert"` or assertive announcements, success and info messages use `role="status"` or polite announcements, and routine updates never use an assertive region.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/**/*.vue`, `app/composables/**` · Src: [3], [1]
- **[A11Y-LIVE-REGIONS-PRE-EXIST] Live regions exist before their message** — Every custom live region stays mounted and only its text changes; it is never created by the same conditional that inserts the message.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/components/shared/ui/OfflineStatusIndicator/**`, `app/components/**/*.vue` · Src: [1], [3]
- **[A11Y-LOADING-STATES-ANNOUNCED] Loading states are announced** — Every loading indicator pairs its visual with `role="status"` text or `aria-busy="true"` on the updating region, not with animation alone.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/domain/game/GameLoading/**`, `app/components/shared/ui/LoadingSpinner/**` · Src: [1], [6]
- **[A11Y-CONNECTIVITY-CHANGES-ANNOUNCED-ONCE] Connectivity changes are announced once each** — Losing connectivity produces one polite announcement and recovering produces one, with no repeated announcement on retries or re-renders.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [1], [6]
- **[A11Y-QUESTION-CHANGES-ANNOUNCED] Question changes are announced** — Moving to another question announces its position and content through a polite live region or the focused element's name, without moving focus away from the navigation control.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/domain/game/GamePlaying/**` · Src: [6], [7], [1]
- **[A11Y-FETCH-ERRORS-PERCEIVABLE] Fetch errors are perceivable** — The fetch-error state either renders inside a `role="alert"` region or receives focus on its heading when it replaces the game, so screen-reader users learn that the request failed.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/domain/game/GameFetchError/**`, `app/components/domain/game/GameStateRenderer/**` · Src: [1], [3]

## 7. Forms

- **[A11Y-CONTROLS-PROGRAMMATIC-LABEL] Every control has a programmatic label** — Every form control has a programmatic label, and removing the `placeholder` of any search or select field still leaves a non-empty accessible name (3.3.2, 4.1.2).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/components/**/*.vue` · Src: [8], [5]
- **[A11Y-RELATED-CONTROLS-GROUPED] Related controls are grouped** — Each group of related controls is wrapped in `fieldset`/`legend` or `role="group"` with `aria-labelledby` pointing at its visible heading (1.3.1).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/domain/game/GameQuestionsFiltersModalContent/**`, `app/components/domain/game/GameSettingsModal/**` · Src: [1], [3]
- **[A11Y-ERRORS-TEXT-ASSOCIATED] Errors are text and associated with their control** — When a control can be invalid, the error is text, the control carries `aria-invalid="true"` and `aria-describedby` pointing at the message, and multi-field errors are summarised (3.3.1, 3.3.3).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/**/*.vue` · Src: [1], [4]
- **[A11Y-NO-CONTEXT-CHANGE-ON-INPUT] Input never changes context** — Selecting a filter, locale or switch value never navigates, reloads or moves focus unexpectedly; changes apply in place or through an explicit apply action (3.2.2).
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [1]

## 8. Contrast and colour

- **[A11Y-TEXT-CONTRAST-MINIMUM] Text meets minimum contrast** — All text, including muted text, placeholders, badges and chips, reaches 4.5:1 (3:1 for large text) against its background in every scanned state (`color-contrast`, 1.4.3); text that the scanner reports as `incomplete` has a dated manual measurement.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [1], [4], [8]
- **[A11Y-TOKEN-PAIRS-MEET-CONTRAST] Text token pairs meet contrast** — Every foreground/background colour pair defined for text computes to at least 4.5:1, with colour opacity modifiers on text included in the computation (1.4.3).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/assets/css/**`, `app/app.config.ts`, `app/config/**` · Src: [1], [4]
- **[A11Y-NON-TEXT-CONTRAST] Non-text elements meet contrast** — User-interface component boundaries, state indicators and focus indicators reach 3:1 against adjacent colours (1.4.11).
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [1], [4]
- **[A11Y-COLOUR-NEVER-ONLY-CUE] Colour is never the only cue** — Every status, selection and validation state conveys its meaning with text, icon or shape in addition to colour (1.4.1).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/components/**/*.vue`, `app/config/**` · Src: [1], [4]
- **[A11Y-INLINE-LINKS-DISTINGUISHABLE] Inline links are distinguishable without colour** — Links inside body text are underlined or otherwise distinguishable without relying on colour (`link-in-text-block`, 1.4.1).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/assets/css/**`, `app/components/docs/**`, `app/components/**/*.vue` · Src: [8], [1]
- **[A11Y-FORCED-COLORS-FOCUS-FALLBACK] Forced-colors fallback exists for drawn indicators** — Focus indicators and control boundaries drawn only with `box-shadow` or `background-image`, which `forced-colors: active` forces to `none`, also have an outline or border fallback.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/assets/css/**`, `app/config/**`, `app/**/*.vue` · Src: [17]
- **[A11Y-FORCED-COLORS-MODE-USABLE] Forced-colors mode is usable** — With `forced-colors: active` emulated, focus rings, control boundaries, selected states and the tutorial spotlight remain visible on every page.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [17]

## 9. Motion

- **[A11Y-SCRIPTED-ANIMATION-HONOURS-REDUCED-MOTION] Scripted animation honours reduced motion** — Every scripted animation timeline or tween branches on the `prefers-reduced-motion` preference and skips transform, rotation, scale and filter animation when it is `reduce` (verified: @vueuse/core 15.0).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/domain/game/GamePlaying/**`, `app/composables/domain/useQuestionCardHighlight/**` · Src: [28], [16], [4]
- **[A11Y-CSS-MOTION-REDUCED-MOTION-OVERRIDE] CSS motion has reduced-motion overrides** — Every keyframe animation, transition and animation utility has a `prefers-reduced-motion: reduce` override or a motion-safe variant, and smooth scrolling applies only under `prefers-reduced-motion: no-preference`.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/assets/css/**`, `app/components/**/*.vue` · Src: [16], [6]
- **[A11Y-REDUCED-MOTION-KEEPS-ESSENTIAL-FEEDBACK] Reduced motion keeps essential feedback** — The reduced-motion branch still applies the final visual state and completes pending callbacks; only decorative motion is dropped.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/domain/game/GamePlaying/**`, `app/composables/domain/useQuestionCardHighlight/**` · Src: [16]
- **[A11Y-LOOPING-MOTION-STOPPABLE] Looping motion can be stopped** — Any animation that starts automatically, lasts more than 5 s and is shown alongside other content is stoppable or stops under reduced motion, unless it is an essential loading indicator (2.2.2).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/assets/css/**`, `app/components/**/*.vue` · Src: [1], [4]
- **[A11Y-NO-FLASHING-ABOVE-THRESHOLD] No flashing above the threshold** — No state transition flashes more than three times in any one second (2.3.1).
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [1], [4]

## 10. Layout and zoom

- **[A11Y-VIEWPORT-ALLOWS-ZOOM] Viewport allows zoom** — The viewport meta declares `width=device-width, initial-scale=1`, disables no user scaling and sets no `maximum-scale` below 5 (`meta-viewport`).
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `nuxt.config.ts` · Src: [8], [4]
- **[A11Y-REFLOW-AT-320-CSS-PX] Content reflows at 320 CSS px** — At 320 CSS px width (400 % zoom of 1280 px), every page and overlay needs no horizontal scrolling and loses no content or function (1.4.10).
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [1], [4]
- **[A11Y-TEXT-RESIZES-TO-200-PERCENT] Text resizes to 200 percent** — At 200 % text size, no label, button text, badge or question text is clipped, overlapped or truncated without a way to read it (1.4.4).
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [1], [4]
- **[A11Y-TEXT-SPACING-OVERRIDES-NO-CLIP] Text-spacing overrides do not clip** — With line-height 1.5, letter-spacing 0.12 em, word-spacing 0.16 em and paragraph spacing 2 em applied, no text is cut off or overlaps (1.4.12).
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [1], [4]
- **[A11Y-NO-FIXED-HEIGHT-TEXT-CONTAINERS] Text containers have no fixed-height clipping** — No container holding translatable text combines a fixed height with clipping or truncation unless the full text stays available through scroll, expansion or an accessible name.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/**/*.vue` · Src: [1]
- **[A11Y-ORIENTATION-NOT-LOCKED] Orientation is not locked** — Neither CSS nor the web app manifest locks the display orientation, and both orientations are usable (1.3.4, `css-orientation-lock`).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `nuxt.config.ts`, `app/assets/css/**` · Src: [8], [1]
- **[A11Y-HOVER-FOCUS-CONTENT-DISMISSIBLE] Hover and focus content meets 1.4.13** — Content shown on hover or focus is dismissible with Escape without moving focus, stays open while the pointer moves onto it, and persists until dismissed or the trigger loses hover and focus (1.4.13).
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [1], [14]

## 11. Pointer and touch

- **[A11Y-TARGET-SIZE-MINIMUM-24-PX] Pointer targets meet 24×24 CSS px** — Every pointer target is at least 24×24 CSS px or spaced so that a 24 px circle centred on it intersects no other target; inline links in sentences are exempt (`target-size`, 2.5.8).
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: high · Src: [1], [2], [8]
- **[A11Y-ACTIVATION-ON-UP-EVENT] Actions activate on the up event** — No action fires on a pointer, mouse or touch down event; activation uses `click` or the up event so sliding off a target cancels it (2.5.2).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.vue`, `app/composables/**` · Src: [1]
- **[A11Y-NO-HOVER-ONLY-FUNCTIONALITY] No functionality is hover-only** — Everything revealed on hover is also reachable by tap and keyboard focus.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/**/*.vue` · Src: [1]

## 12. Content

- **[A11Y-IMAGES-APPROPRIATE-ALTERNATIVES] Images have text alternatives matching their role** — Informative images have an `alt` describing their purpose, decorative images have `alt=""`, and decorative icons next to text are hidden from assistive technology while standalone informative icons have a text alternative (`image-alt`, `svg-img-alt`, 1.1.1).
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/**/*.vue` · Src: [8], [4]
- **[A11Y-LINK-PURPOSE-CLEAR] Link purpose is clear** — Link text identifies its destination without surrounding context, and links opening a new tab say so in their name or an announced icon (2.4.4).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/**/*.vue`, `app/i18n/locales/**` · Src: [1], [4]
- **[A11Y-CONSISTENT-NAVIGATION-IDENTIFICATION] Navigation and identification are consistent** — Repeated navigation keeps the same relative order on every route, the same icon and label always denote the same function, and help entry points keep the same relative position on every page that offers them (3.2.3, 3.2.4, 3.2.6).
  Evidence: `static` · Diff: ✓ · Severity: low · Look: `app/components/**/*.vue`, `app/layouts/**` · Src: [1]
- **[A11Y-OFFLINE-ERROR-PAGES-REAL-PAGES] Offline and error pages are real pages** — The offline page and the error page each render an `h1`, explanatory text and a keyboard-reachable route back to the game or home.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/pages/offline/**`, `app/pages/**` · Src: [1], [6]

## 13. Statement and manual test protocol

- **[A11Y-TARGET-STANDARD-DECLARED] Target standard is declared** — The decision doc declares the conformance target and how it relates to the national and European accessibility standards, consistent with the rule set the automated scans apply.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [22], [8], project: docs/accessibility.md
- **[A11Y-STATEMENT-LINKED-COMPLETE] Accessibility statement is linked and complete** — When an accessibility statement is published, it is an accessible page reachable from every page, states the conformance level, lists non-accessible content, provides a contact and recourse path, and is dated and re-validated within the documented RGAA interval.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/domain/home/HomeFooter/**`, `app/pages/**` · Src: [21], project: docs/accessibility.md
- **[A11Y-MANUAL-PROTOCOL-DEFINED] Manual assistive-technology protocol is defined** — The decision doc defines named assistive-technology pairs, per-page task scripts, a manual or scripted check for each success criterion that automated scans cannot prove, and compensating manual checks for known third-party gaps.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [21], [4], [14], [1], project: docs/accessibility.md
- **[A11Y-MANUAL-PROTOCOL-EXECUTED-PER-RELEASE] Manual protocol is executed per release** — Each release has dated screen-reader, keyboard-only and zoom results tied to a commit SHA and covering every task script, retained with the scanner output and version so a result can be reproduced.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [21], [4], [8], project: docs/accessibility.md

## 14. Platinum aims

- **[A11Y-ENHANCED-CONTRAST-BODY-TEXT] Body text reaches enhanced contrast** — Body text reaches 7:1 (4.5:1 for large text) against its background in every scanned state (1.4.6, WCAG level AAA).
  Evidence: `runtime` · Diff: ✗ · Target: reach · Severity: low · Src: [1]
- **[A11Y-LONG-FORM-TEXT-VISUAL-PRESENTATION] Long-form text has enhanced visual presentation** — Blocks of long-form text, such as rules and documentation pages, are no wider than 80 characters, are not justified and use line spacing of at least 1.5 within paragraphs (1.4.8, WCAG level AAA).
  Evidence: `runtime` · Diff: ✗ · Target: reach · Severity: info · Src: [1]

## Sources

[1] Web Content Accessibility Guidelines (WCAG) 2.2 — https://www.w3.org/TR/WCAG22/ — fetched 2026-10-31 (W3C Recommendation, 12 December 2024)
[2] What's New in WCAG 2.2 — https://www.w3.org/WAI/standards-guidelines/wcag/new-in-22/ — fetched 2026-10-31 (WAI, updated 5 October 2023)
[3] How to Meet WCAG 2.2 (Quick Reference) — https://www.w3.org/WAI/WCAG22/quickref/ — fetched 2026-10-31 (WCAG 2.2)
[4] The A11Y Project Checklist — https://www.a11yproject.com/checklist/ — fetched 2026-10-31 (2013–2024 edition)
[5] Vue.js Accessibility — https://vuejs.org/guide/best-practices/accessibility.html — fetched 2026-10-31 (Vue 3 docs)
[6] Nuxt accessibility best practices — https://nuxt.com/docs/4.x/guide/best-practices/accessibility — fetched 2026-10-31 (Nuxt 4.x docs)
[7] NuxtRouteAnnouncer component — https://nuxt.com/docs/4.x/api/components/nuxt-route-announcer — fetched 2026-10-31 (Nuxt 4.x, available since 3.12)
[8] axe-core rule descriptions — https://github.com/dequelabs/axe-core/blob/develop/doc/rule-descriptions.md — fetched 2026-10-31 (axe-core 4.14 ruleset)
[9] APG Dialog (Modal) Pattern — https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/ — fetched 2026-10-31 (WAI-ARIA APG)
[10] APG Menu Button Pattern — https://www.w3.org/WAI/ARIA/apg/patterns/menu-button/ — fetched 2026-10-31 (WAI-ARIA APG)
[11] APG Listbox Pattern — https://www.w3.org/WAI/ARIA/apg/patterns/listbox/ — fetched 2026-10-31 (WAI-ARIA APG)
[12] APG Combobox Pattern — https://www.w3.org/WAI/ARIA/apg/patterns/combobox/ — fetched 2026-10-31 (WAI-ARIA APG)
[13] APG Tabs Pattern — https://www.w3.org/WAI/ARIA/apg/patterns/tabs/ — fetched 2026-10-31 (WAI-ARIA APG)
[14] APG Tooltip Pattern — https://www.w3.org/WAI/ARIA/apg/patterns/tooltip/ — fetched 2026-10-31 (work in progress, no task force consensus)
[15] APG Switch Pattern — https://www.w3.org/WAI/ARIA/apg/patterns/switch/ — fetched 2026-10-31 (WAI-ARIA APG)
[16] MDN prefers-reduced-motion — https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion — fetched 2026-10-31 (last modified 2026-06-10)
[17] MDN forced-colors — https://developer.mozilla.org/en-US/docs/Web/CSS/@media/forced-colors — fetched 2026-10-31 (last modified 2026-04-20)
[19] MDN aria-keyshortcuts — https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Reference/Attributes/aria-keyshortcuts — fetched 2026-10-31 (last modified 2025-05-12)
[21] RGAA — Déclaration d'accessibilité — https://accessibilite.numerique.gouv.fr/obligations/declaration-accessibilite/ — fetched 2026-10-31 (RGAA 4.1.2)
[22] RGAA — Rappel du champ d'application — https://accessibilite.numerique.gouv.fr/obligations/champ-application/ — fetched 2026-10-31 (RGAA 4.1.2)
[23] Nuxt UI Button — https://ui.nuxt.com/docs/components/button — fetched 2026-10-31 (library @nuxt/ui 4.12.0)
[24] Nuxt UI defineShortcuts — https://ui.nuxt.com/docs/composables/define-shortcuts — fetched 2026-10-31 (library @nuxt/ui 4.12.0)
[25] Nuxt UI Modal — https://ui.nuxt.com/docs/components/modal — fetched 2026-10-31 (library @nuxt/ui 4.12.0, docs and dist/runtime/components/Modal.vue)
[26] Nuxt UI Slideover — https://ui.nuxt.com/docs/components/slideover — fetched 2026-10-31 (library @nuxt/ui 4.12.0)
[27] Nuxt UI Main — https://ui.nuxt.com/docs/components/main — fetched 2026-10-31 (library @nuxt/ui 4.12.0)
[28] VueUse usePreferredReducedMotion — https://vueuse.org/core/usePreferredReducedMotion — fetched 2026-10-31 (library @vueuse/core 15.0.0)
[29] Vue Composition API helpers (useId) — https://vuejs.org/api/composition-api-helpers — fetched 2026-10-31 (library vue 3.5.44)
[30] Nuxt UI Popover — https://ui.nuxt.com/docs/components/popover — fetched 2026-10-31 (library @nuxt/ui 4.12.0)
