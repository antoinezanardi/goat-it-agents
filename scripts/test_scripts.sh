#!/usr/bin/env bash
set -euo pipefail

# Run the unit tests of every script under scripts/. Usage: bash scripts/test_scripts.sh
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
DIRS="$(find "${ROOT}/scripts" -type f -name 'test_*.py' -exec dirname {} \; | sort -u)"
if [[ -z "${DIRS}" ]]; then
  echo "No script tests found" >&2
  exit 1
fi
while IFS= read -r dir; do
  [[ -n "${dir}" ]] || continue
  echo "== ${dir#"${ROOT}/"}"
  python3 -m unittest discover -s "${dir}" -p 'test_*.py'
done <<< "${DIRS}"
