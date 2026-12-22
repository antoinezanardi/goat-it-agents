# A11Y — Accessibility

Conformance of the Goat It web game with WCAG 2.2 level AAA: automated accessibility scan coverage, document structure and semantics, keyboard operation and shortcuts, focus management across overlays, the tutorial and client-side navigation, ARIA widget patterns, status messages, form labelling, contrast, motion, reflow and zoom, pointer targets, content alternatives, and the accessibility statement and manual assistive-technology protocol. The UI component library provides focus trapping, ARIA wiring and keyboard support for its primitives, but every application-level composition (names, focus restoration, live regions, motion) is audited here.

The professional bar is conformance verified by automated scans plus a documented manual assistive-technology protocol, because automated rules prove only part of WCAG.

**Decision doc:** `docs/accessibility.md` (section `## GOAT audit decisions`; scope: WCAG target, axe rule set and recorded exclusions, manual assistive-technology protocol, accessibility statement). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** `lang` attributes and language of parts → I18N · hardcoded `aria-label`/`alt`/`title` strings → I18N · EAA and RGAA legal applicability → PRIV · toast duration and timing hygiene, animation durations and easing → UX · page title uniqueness for search → SEO · cross-browser test matrix → TEST · CI required-check governance → CICD · manifest correctness → PWA

## Contents

- [1. Focus management](#1-focus-management)
- [2. Status messages](#2-status-messages)
- [3. Structure and semantics](#3-structure-and-semantics)
- [4. Pointer and touch](#4-pointer-and-touch)
- [5. Statement and manual test protocol](#5-statement-and-manual-test-protocol)
- [Sources](#sources)

## 1. Focus management

- **[A11Y-TUTORIAL-STEP-FOCUS-MANAGEMENT] Tutorial manages focus per step** — Each tutorial popover has an accessible name equal to the step title, moves focus into the popover, exposes the step position, closes on Escape, and on finish or skip restores focus to the origin element or a logical successor.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [4], [1]

## 2. Status messages

- **[A11Y-CONNECTIVITY-CHANGES-ANNOUNCED-ONCE] Connectivity changes are announced once each** — Losing connectivity produces one polite announcement and recovering produces one, with no repeated announcement on retries or re-renders.
  Evidence: `runtime` · Diff: ✗ · Severity: medium · Src: [1], [2]
- **[A11Y-QUESTION-CHANGES-ANNOUNCED] Question changes are announced** — Moving to another question announces its position and content through a polite live region or the focused element's name, without moving focus away from the navigation control.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/domain/game/GamePlaying/**` · Src: [2], [3], [1]

## 3. Structure and semantics

- **[A11Y-SINGLE-MAIN-ELEMENT-SOURCE] Only one main element is authored** — No layout, page or component renders a second `main` element or `role="main"` next to the one supplied by the main-content component (verified: @nuxt/ui 4.12).
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/App.vue`, `app/layouts/**`, `app/pages/**`, `app/components/**/*.vue` · Src: [5], [6]

## 4. Pointer and touch

- **[A11Y-PRIMARY-TOUCH-CONTROLS-STYLED-44] Primary touch controls are styled to 44 px** — Primary touch controls reach at least 44×44 CSS px including padding, as established by their source styles.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/domain/home/**`, `app/components/domain/game/**`, `app/utils/ui/**` · Src: [8]

## 5. Statement and manual test protocol

- **[A11Y-STATEMENT-RGAA-INTERVAL] The statement follows the RGAA interval** — A published accessibility statement is re-validated within the documented RGAA interval.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/domain/home/HomeFooter/**`, `app/pages/**` · Src: [7], project: docs/accessibility.md

## Sources

[1] Web Content Accessibility Guidelines (WCAG) 2.2 — https://www.w3.org/TR/WCAG22/ — fetched 2026-10-31 (W3C Recommendation, 12 December 2024)
[2] Nuxt accessibility best practices — https://nuxt.com/docs/4.x/guide/best-practices/accessibility — fetched 2026-10-31 (Nuxt 4.x docs)
[3] NuxtRouteAnnouncer component — https://nuxt.com/docs/4.x/api/components/nuxt-route-announcer — fetched 2026-10-31 (Nuxt 4.x, available since 3.12)
[4] APG Dialog (Modal) Pattern — https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/ — fetched 2026-10-31 (WAI-ARIA APG)
[5] Nuxt UI Main — https://ui.nuxt.com/docs/components/main — fetched 2026-10-31 (library @nuxt/ui 4.12.0)
[6] axe-core rule descriptions — https://github.com/dequelabs/axe-core/blob/develop/doc/rule-descriptions.md — fetched 2026-10-31 (axe-core 4.14 ruleset)
[7] RGAA — Déclaration d'accessibilité — https://accessibilite.numerique.gouv.fr/obligations/declaration-accessibilite/ — fetched 2026-10-31 (RGAA 4.1.2)
[8] Apple Human Interface Guidelines — Accessibility — https://developer.apple.com/design/human-interface-guidelines/accessibility.md — fetched 2026-10-31 (2026, change log 2025-06-09)
