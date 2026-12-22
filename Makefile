SHELL := /bin/bash

JSON_FILES := goat-rulebook/registry.json schemas/repo-profile.schema.json schemas/goat-rulebook-registry.schema.json schemas/goat-rulebook-pack.schema.json schemas/goat-rulebook-overlay.schema.json goat-rulebook/packs/goat-it-api/manifest.json goat-rulebook/packs/goat-it-web-game/manifest.json scripts/templates/agents-permissions-fixture.json goat-rulebook/packs/goat-it-api/audit/pointers.json goat-rulebook/packs/goat-it-web-game/audit/pointers.json schemas/goat-rulebook-pointers.schema.json

.PHONY: help check validate-rulebook validate-permissions test-scripts

help: ## List the available targets
	@set -euo pipefail; grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | sed -E 's/:.*## / - /'

check: ## Run the full quality gate in profile order
	@set -euo pipefail; $(MAKE) --no-print-directory validate-rulebook; $(MAKE) --no-print-directory validate-permissions; $(MAKE) --no-print-directory test-scripts

validate-rulebook: ## Validate JSON documents and Goat Audit packs (validateRulebook step)
	@set -euo pipefail; for file in $(JSON_FILES); do jq -s -e 'length == 1 and (.[0] | type == "object")' "$$file" > /dev/null || { echo "invalid JSON document: $$file" >&2; exit 1; }; done
	@set -euo pipefail; python3 scripts/rulebook/compose_audit_packs.py verify

validate-permissions: ## Validate canonical agent and config permissions (validatePermissions step)
	@set -euo pipefail; python3 scripts/templates/validate-agents-permissions.py

test-scripts: ## Run the unit tests of every script (testScripts step)
	@set -euo pipefail; bash scripts/test_scripts.sh
