# PRIV — Privacy, compliance & legal

Personal-data and legal compliance of the Goat It web game under EU and French law: the inventory of every cookie, browser storage item, log, Sentry event and third-party recipient; ePrivacy and CNIL cookie rules (exemptions, consent, 13-month benchmark); the privacy policy; processors and international transfers (Sentry region, DPF/SCC); Sentry v11 `dataCollection` minimisation and IP handling; data-subject rights; the LCEN art. 1-1 legal notice; the legal applicability of RGAA and the European Accessibility Act; audience protection for adult content; terms, intellectual property and asset licences; records of processing, DPIA screening and dark patterns. Checks that depend on facts outside the repository (publisher status, contracts, Sentry organization settings) are `manual` and need legal or account-owner confirmation. This is not legal advice.

The professional bar is a product whose documented processing inventory is the single reference for the policy, the cookie notice and the code, and whose data collection is minimal by construction.

**Decision doc:** `docs/privacy.md` (section `## GOAT audit decisions`). **Not in this category:** cookie `Secure`/`SameSite`/`HttpOnly`/scope flags, secrets in client storage, secrets and logged-field allowlist in server logs, outbound header allowlist → SEC · Sentry initialization, environment, release, sampling and noise filters → OPS · log rotation and runbooks → OPS · adult-content default in the domain logic → LOGIC · service-worker precache scope → PWA · accessibility statement content and WCAG conformance → A11Y · third-party npm licence inventory and notices, package licence field → SUP · TLS and reverse-proxy contract → PLAT. **Diff triggers:** see the category index in `audit/index.md`.

## Contents

- [1. Cookie and storage rules](#1-cookie-and-storage-rules)
- [2. Transparency (privacy policy)](#2-transparency-privacy-policy)
- [3. Third parties and transfers](#3-third-parties-and-transfers)
- [4. Data-subject rights](#4-data-subject-rights)
- [5. Legal notice (LCEN art. 1-1)](#5-legal-notice-lcen-art-1-1)
- [6. Accessibility legal obligations](#6-accessibility-legal-obligations)
- [7. Audience and content](#7-audience-and-content)
- [8. Terms, intellectual property and licences](#8-terms-intellectual-property-and-licences)
- [Sources](#sources)

## 1. Cookie and storage rules

- **[PRIV-CLIENT-SENTRY-EPRIVACY-ASSESSED] Client-side Sentry ePrivacy assessment** — A dated note concludes whether the browser Sentry SDK, which reads the User-Agent and referrer from the terminal, is strictly necessary for security and exempt, or must be consent-gated or disabled in the browser.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [2], [4], [12], project: docs/privacy.md

## 2. Transparency (privacy policy)

- **[PRIV-POLICY-PAGE-EXISTS] Privacy policy page exists** — A privacy-policy route exists and renders a complete policy, not a placeholder.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Look: `app/pages/**` · Src: [1], [17]
- **[PRIV-POLICY-IN-ALL-UI-LANGUAGES] Policy in every UI language** — The policy content exists in every supported interface locale, and the versions carry the same sections and the same update date.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `content/**`, `app/i18n/locales/**` · Src: [1], [17]
- **[PRIV-POLICY-LINKED-EVERYWHERE] Policy linked from every page** — A privacy-policy link is reachable from the home footer, the docs layout, the game page and the offline page.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: high · Look: `app/components/domain/home/HomeFooter/**`, `app/layouts/**`, `app/components/domain/game/GameSettingsModal/**`, `app/pages/**` · Src: [5]
- **[PRIV-CONTROLLER-IDENTITY-STATED] Controller identity and contact stated** — The policy names the controller (legal name or denomination), a postal address and a privacy contact email, and gives DPO details only if one is designated.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [5], [17]
- **[PRIV-PURPOSES-LEGAL-BASES-STATED] Purposes and legal bases per processing** — The policy gives a purpose and an Art. 6 legal basis for every documented processing activity.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [17], project: docs/privacy.md
- **[PRIV-RETENTION-PER-PROCESSING-STATED] Retention per processing stated** — The policy states a retention period or criterion for every documented processing activity, consistent with the privacy decision document.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [17], [3], project: docs/privacy.md
- **[PRIV-RECIPIENTS-TRANSFERS-STATED] Recipients and transfers stated** — The policy names every documented recipient, identifies recipients outside the EU with the safeguard used (EU-US Data Privacy Framework, SCC fallback) and explains how to obtain a copy of it.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [17], [11], [13], project: docs/privacy.md
- **[PRIV-RIGHTS-AND-CNIL-COMPLAINT-STATED] Rights and CNIL complaint stated** — The policy lists access, rectification, erasure, restriction and objection with the channel to use, and the right to lodge a complaint with the CNIL (name, address and website).
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [17], [5]

## 3. Third parties and transfers

- **[PRIV-UPTIME-MONITOR-DPA-SIGNED] Uptime monitor DPA signed** — The uptime-monitoring provider DPA, offered only on request, is signed and on file, and its monitoring locations and non-EU sub-processors are reviewed.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [15]
- **[PRIV-UPSTREAM-API-ROLE-CLARIFIED] Upstream API role clarified** — The register states whether the upstream Goat It API operator is a separate controller, joint controller or processor, and an Art. 28 agreement exists if it is a processor.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [18], project: docs/privacy.md

## 4. Data-subject rights

- **[PRIV-CONTACT-CHANNEL-EXISTS] Privacy contact channel exists** — A monitored privacy email or form is published in the privacy policy and the legal notice.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [17]

## 5. Legal notice (LCEN art. 1-1)

- **[PRIV-LEGAL-NOTICE-PAGE-SERVER-RENDERED] Legal notice page exists and is server-rendered** — A legal-notice (mentions légales) route exists with content at least in French, and answers 200 with its full text in the server-rendered HTML, readable without JavaScript.
  Evidence: `static` · Diff: ✓ · Core: ✓ · Severity: critical · Look: `app/pages/**` · Src: [7], [5], [20]
- **[PRIV-PUBLISHER-DIRECTOR-HOST-IDENTIFIED] Publisher, publication director and host identified** — The notice identifies the publisher (individual: name, first name, domicile, phone; company: denomination, legal form, capital, seat, RCS/RNE number, VAT where applicable) or a legal review confirms the LCEN art. 1-1 II non-professional option with the identity actually transmitted, names the publication director (or co-director), and gives the host name or denomination, address and phone number.
  Evidence: `manual` · Diff: ✗ · Severity: high · Src: [7]
- **[PRIV-LEGAL-NOTICE-LINKED-EVERYWHERE] Legal notice linked from every page** — A legal-notice link is present in the home footer, the docs layout, the game page and the offline page, not only inside the privacy policy.
  Evidence: `static` · Diff: ✓ · Severity: high · Look: `app/components/domain/home/HomeFooter/**`, `app/layouts/**`, `app/components/domain/game/GameSettingsModal/**`, `app/pages/**` · Src: [5]

## 6. Accessibility legal obligations

- **[PRIV-RGAA-SCOPE-ASSESSED] RGAA scope assessed** — A dated legal memo concludes whether the publisher falls under the French RGAA obligation (public body, private delegate of a public service, public-interest body, or company above the turnover threshold) and records the result.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [8], project: docs/privacy.md
- **[PRIV-EAA-APPLICABILITY-ASSESSED] European Accessibility Act applicability assessed** — A dated legal memo records whether the game is a service listed by the European Accessibility Act (applicable since 28 June 2025) and whether the microenterprise exemption (fewer than 10 staff and at most €2 M turnover or balance sheet) applies, with a revisit trigger such as adding paid features.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [9], [10]

## 7. Audience and content

- **[PRIV-NO-ADULT-QUESTION-BEFORE-OPT-IN] No adult question before opt-in** — With cleared cookies, a game session shows no question flagged as adult content and every random-questions request excludes adult content until the player turns the adult-content setting on.
  Evidence: `runtime` · Diff: ✗ · Severity: high · Src: [16], [19]
- **[PRIV-ADULT-OPT-IN-EXPLAINED] Adult opt-in explained** — The adult-content setting states, in every supported locale and before the player enables it, that enabling it shows mature questions.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `app/components/domain/game/GameSettingsModal/**`, `app/i18n/locales/**` · Src: [16], [19]
- **[PRIV-AUDIENCE-NOTICE-ART-8-DOCUMENTED] Audience notice and Art. 8 position documented** — The terms or footer state that the game may contain mature content and is not directed at young children (no age gate is claimed if none exists), and the privacy decision document records that no consent-based processing of users below the documented digital-consent age exists, to revisit when analytics or accounts are added.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [16], [19], project: docs/privacy.md

## 8. Terms, intellectual property and licences

- **[PRIV-TERMS-OF-USE-PUBLISHED] Terms of use published** — Terms of use state acceptable use, IP ownership, warranty disclaimer, liability limitation, governing law and contact.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [5]
- **[PRIV-FONT-ICON-LICENCES-SHIPPED] Font and icon licences shipped** — The self-hosted font files are distributed with the SIL Open Font License 1.1 text and copyright notice (reserved font names respected if modified), and the ISC copyright and permission notice for the icons inlined into the client bundle is published with the app.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `public/fonts/**` · Src: [14]
- **[PRIV-IMAGE-RIGHTS-DOCUMENTED] Image rights documented** — Every shipped image, social preview, logo, PWA icon and screenshot has a recorded author and licence, or is recorded as original work.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Look: `public/img/**`, `public/pwa/**` · Src: [6], project: docs/privacy.md
- **[PRIV-QUESTION-CONTENT-LICENCE-DOCUMENTED] Question content licence documented** — The licence and attribution terms of the upstream question bank are recorded, and question source links stay displayed wherever those terms require attribution.
  Evidence: `manual` · Diff: ✗ · Severity: medium · Src: [6]

## Sources

[1] GDPR.eu — GDPR checklist for data controllers — https://gdpr.eu/checklist/ — fetched 2026-10-31 (no date shown)
[2] CNIL — Questions-réponses lignes directrices et recommandation cookies — https://www.cnil.fr/fr/cookies-et-autres-traceurs/regles/cookies/FAQ — fetched 2026-10-31 (29 April 2026)
[3] CNIL — Les durées de conservation des données — https://www.cnil.fr/fr/passer-laction/les-durees-de-conservation-des-donnees — fetched 2026-10-31 (2 April 2026)
[4] EDPB — Guidelines 2/2023 on Technical Scope of Art. 5(3) ePrivacy Directive — https://www.edpb.europa.eu/our-work-tools/documents/public-consultations/2023/guidelines-22023-technical-scope-art-53-eprivacy_en — fetched 2026-10-31 (v2.0, Oct 2024)
[5] Service-Public Entreprendre — Mentions obligatoires sur le site internet d'une entreprise — https://entreprendre.service-public.fr/vosdroits/F37351 — fetched 2026-10-31 (verified 13 Oct 2026)
[6] economie.gouv.fr — Mentions sur votre site internet : les obligations à respecter — https://www.economie.gouv.fr/entreprises/site-internet-mentions-obligatoires — fetched 2026-10-31 (11 Dec 2025)
[7] Légifrance — LCEN art. 1-1 — https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000049568614 — fetched 2026-10-31 (in force 23 May 2024)
[8] RGAA — Rappel du champ d'application — https://accessibilite.numerique.gouv.fr/obligations/champ-application/ — fetched 2026-10-31 (RGAA 4.1.2)
[9] European Commission — European Accessibility Act — https://commission.europa.eu/strategy-and-policy/policies/justice-and-fundamental-rights/disability/union-equality-strategy-rights-persons-disabilities-2021-2030/european-accessibility-act_en — fetched 2026-10-31 (accessed 2026-10-31)
[10] CCPC — EAA guidelines for microenterprises — https://www.ccpc.ie/enforcement-and-regulation/market-surveillance/accessibility/accessibility-for-businesses/european-accessibility-act-guidelines-for-microenterprises — fetched 2026-10-31 (2025/2026)
[11] Sentry — Data Processing Addendum — https://sentry.io/legal/dpa/ — fetched 2026-10-31 (5.1.0, 29 May 2024)
[12] Sentry — Data Collected for Browser JavaScript — https://docs.sentry.io/platforms/javascript/data-management/data-collected/ — fetched 2026-10-31 (@sentry/nuxt 11.x docs)
[13] European Commission — EU-US data transfers — https://commission.europa.eu/law/law-topic/data-protection/international-dimension-data-protection/eu-us-data-transfers_en — fetched 2026-10-31 (DPF adequacy 10 July 2023)
[14] SIL — SIL Open Font License — https://openfontlicense.org/ — fetched 2026-10-31 (OFL 1.1; FAQ update 7 Nov 2023)
[15] UptimeRobot — Privacy Policy — https://uptimerobot.com/privacy/ — fetched 2026-10-31 (updated 13 Oct 2026)
[16] GDPR.eu — Art. 8 conditions applicable to child's consent — https://gdpr.eu/article-8-childs-consent/ — fetched 2026-10-31 (accessed 2026-10-31)
[17] GDPR.eu — Art. 13 information to be provided — https://gdpr.eu/article-13-personal-data-collected/ — fetched 2026-10-31 (accessed 2026-10-31)
[18] GDPR.eu — Art. 28 processor — https://gdpr.eu/article-28-processor/ — fetched 2026-10-31 (accessed 2026-10-31)
[19] CNIL — Les droits numériques des mineurs — https://www.cnil.fr/fr/enjeux-numeriques/les-droits-numeriques-des-mineurs — fetched 2026-10-31 (undated)
[20] CNIL — Les mentions légales sur un site web, est-ce obligatoire ? — https://www.cnil.fr/fr/cnil-direct/question/les-mentions-legales-sur-un-site-web-est-ce-obligatoire — fetched 2026-10-31 (undated)
