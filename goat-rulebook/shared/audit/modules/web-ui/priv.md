# PRIV — web-ui module

## Data inventory and minimization

- **[PRIV-COOKIE-REGISTER-MATCHES-ENUM] Cookie register matches the declared cookie names** — The cookie register has exactly one row per cookie name declared in the single cookie-name definition, each with name, purpose, exemption basis, lifetime and recipient, and a change to the definition updates the register in the same change.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [1], [2], project: @decision
- **[PRIV-TERMINAL-STORAGE-REGISTERED] Non-cookie terminal storage registered** — The register lists every non-cookie terminal store (for example client databases and service-worker Cache Storage) with purpose, contents, lifetime and clearing path, and classifies any service worker and its caches as strictly necessary for a user-requested feature.
  Evidence: `static` · Diff: ✓ · Severity: high · Src: [2], [3], [4], project: @decision
- **[PRIV-NO-UNREGISTERED-TRACKER] No unregistered storage or tracker in source** — Source and dependencies contain no browser-storage access, analytics, advertising, pixel, fingerprinting, A/B-testing or social-embed SDK beyond the registered items, and every cookie name read or written comes from the single cookie-name definition.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Src: [2], [3]
- **[PRIV-RUNTIME-STORAGE-MATCHES-REGISTER] Runtime storage matches the register** — On a cold load of each public page with cleared site data, the browser shows only registered cookies and storage items, and only same-origin requests plus the documented third-party origins.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [2], [3], [4], project: @decision
- **[PRIV-REGISTER-DRIFT-GUARD-AUTOMATED] Register drift guard automated** — An automated check fails when the cookie names declared in code and the rows of the cookie register differ, so the register stays an accurate record of processing between audits.
  Evidence: `static` · Diff: ✓ · Severity: low · Src: [5], [1], project: @decision

## Cookie and storage rules

- **[PRIV-EXEMPTION-ANALYSIS-PER-TRACKER] Written exemption analysis per tracker** — Each cookie and storage item is mapped to art. 82 of the loi Informatique et Libertés and the CNIL exemption list, including whether each user preference qualifies as an expected interface personalisation, and the conclusion is dated.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [1], [2], project: @decision
- **[PRIV-NO-NON-EXEMPT-TRACKER-BEFORE-CONSENT] No non-exempt tracker before consent** — A cold load with cleared storage and no recorded choice reads or writes no non-exempt tracker and sends no request to a non-exempt third party.
  Evidence: `runtime` · Diff: ✗ · Core: ✓ · Severity: critical · Src: [1], [2]
- **[PRIV-COOKIE-LIFETIME-CAPPED] Cookie lifetime capped at 13 months** — Every cookie lifetime is at most 13 months, the CNIL tracker-lifetime benchmark, set through shared default cookie options, or is a shorter value justified in the register.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [6], project: @decision
- **[PRIV-NO-SILENT-LIFETIME-EXTENSION] No silent lifetime extension** — Cookies are rewritten only when their value changes, never on every visit or read, so the expiry is not extended automatically.
  Evidence: `static` · Diff: ✓ · Severity: medium · Src: [6]
- **[PRIV-CONSENT-MECHANISM-COMPLIANT] Consent mechanism meets CNIL rules** — When a consent banner or any non-exempt tracker is introduced, accept-all and refuse-all sit at the same level and format, no box is pre-ticked, one click refuses, closing or ignoring counts as refusal, a refusal stops every non-exempt read and write, a persistent control withdraws consent as easily as it was given, each choice is archived with timestamp, interface or policy version and purposes, consent and refusal are stored for the documented consent lifetime, and analytics is either anonymous first-party measurement under the CNIL exemption or consent-gated within the documented identifier lifetime and retention cap.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [2], [3], project: @decision
- **[PRIV-EXEMPT-ITEMS-IN-NOTICE] Exempt items described in a notice** — A cookie and storage notice names each exempt cookie and storage item with its purpose and lifetime, even though no consent is required.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [2]
- **[PRIV-NO-DARK-PATTERNS] No dark patterns** — A review of the whole product against CNIL guidance finds no misleading consent or settings interface, no nagging, no obstructed refusal and no confusing toggle defaults.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [2], [3]

## Sources

[1] CNIL — Cookies et traceurs : que dit la loi ? — https://www.cnil.fr/fr/cookies-et-autres-traceurs/que-dit-la-loi — fetched 2026-10-31 (29 Sept 2020)
[2] CNIL — Questions-réponses lignes directrices et recommandation cookies — https://www.cnil.fr/fr/cookies-et-autres-traceurs/regles/cookies/FAQ — fetched 2026-10-31 (29 April 2026)
[3] CNIL — Cookies et traceurs : comment mettre mon site web en conformité ? — https://www.cnil.fr/fr/cookies-et-autres-traceurs/regles/cookies/comment-mettre-mon-site-web-en-conformite — fetched 2026-10-31 (1 Oct 2020)
[4] EDPB — Guidelines 2/2023 on Technical Scope of Art. 5(3) ePrivacy Directive — https://www.edpb.europa.eu/our-work-tools/documents/public-consultations/2023/guidelines-22023-technical-scope-art-53-eprivacy_en — fetched 2026-10-31 (v2.0, Oct 2024)
[5] GDPR.eu — Art. 30 records of processing activities — https://gdpr.eu/article-30-records-of-processing-activities/ — fetched 2026-10-31 (accessed 2026-10-31)
[6] CNIL — Cookies : solutions pour les outils de mesure d'audience — https://www.cnil.fr/fr/cookies-et-autres-traceurs/regles/cookies-solutions-pour-les-outils-de-mesure-daudience — fetched 2026-10-31 (4 July 2025)
