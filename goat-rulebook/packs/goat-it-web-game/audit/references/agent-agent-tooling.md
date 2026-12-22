# AGENT — AI-agent tooling hygiene

Hygiene of the AI-agent tooling that builds and reviews the Goat It web game: the root agent guide, the canonical OpenCode V2 agents, skills and commands under `.opencode/agents/**`, `.opencode/skills/**` and `.opencode/commands/**`, the repository OpenCode configuration and V2 permission model, the managed read-only Goat Rulebook under `.opencode/goat-rulebook/**`, the vendor instruction surfaces, and the GOAT audit references themselves. The bar: every instruction an agent reads is true for this repository today, every cross-reference resolves, every tag family and reference file matches its definition, V2 permissions enforce each agent's role (only the mutation operator stages, commits or pushes; nothing destructive), and no agent rule contradicts `docs/`.

**Decision doc:** `docs/architecture.md` (section `## GOAT audit decisions`).

**Not in this category:** human documentation drift (README, CONTRIBUTING, `docs/**` accuracy, docs index) → DOCS · CI workflows, PR checks and repository settings (including CodeRabbit review gating) → CICD · OpenCode plugin and skill package supply chain → SUP · placement of application files → ARCH · lint and TypeScript rules → CODE · test conventions content and test strategy → TEST · secrets in code or config → SEC. **Diff triggers:** see the category index in `audit/index.md`.
