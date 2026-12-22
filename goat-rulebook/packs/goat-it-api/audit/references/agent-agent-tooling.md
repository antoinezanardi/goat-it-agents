# AGENT — AI-agent tooling hygiene

Hygiene of the AI-agent tooling that builds and reviews the Goat It API: the root agent guide contract, the OpenCode V2 agents, skills and commands under `.opencode/agents/**`, `.opencode/skills/**` and `.opencode/commands/**`, the repository OpenCode configuration and V2 permission model, the managed read-only Goat Rulebook under `.opencode/goat-rulebook/**`, the repository-owned `goat-rulebook/` overlay and its `overlay.json`, the vendor instruction surfaces, and the GOAT audit references themselves. Documentation paths follow the fixed conventions (`docs/architecture.md`, `docs/specs/`, `docs/plans/`, `docs/audits/`). The bar: every instruction an agent reads is true for this repository today, every cross-reference resolves, V2 permissions enforce each agent's role, the managed rulebook cannot be edited in place, repository-specific rulebook changes go through the committed overlay, and no agent rule contradicts the maintained documentation.

**Decision doc:** `docs/architecture.md` (section `## GOAT audit decisions`). **Diff triggers:** see the category index in `audit/index.md`.

**Not in this category:** human documentation drift (README, CONTRIBUTING, guide content) → DOCS · CI workflows, required checks and repository settings → CICD · OpenCode plugin and skill package supply chain → SUP · application file placement → ARCH · lint and TypeScript rules → CODE · test strategy and test-file conventions → TEST · secrets in code or config → SEC

## Contents

- [1. GOAT Rulebook self-integrity](#1-goat-rulebook-self-integrity)

## 1. GOAT Rulebook self-integrity

- **[AGENT-DECLARES-MEMPALACE-PROTOCOL] Every agent declares the MemPalace session protocol** — Every agent definition references the MemPalace session protocol owned by the root agent guide instead of restating its tool list, and every agent names the single canonical wing declared by that protocol.
  Evidence: `static` · Diff: ✓ · Severity: medium · Look: `AGENTS.md`, `.opencode/agents/*.md` · Src: project: AGENTS.md
