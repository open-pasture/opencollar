#!/usr/bin/env bash
# Test exactly the files we offer for download, outside the checkout.
set -euo pipefail
cd "$(dirname "$0")/.."
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
files=(
  LICENSE NOTICE LICENSES/CC-BY-4.0.txt
  docs/iteration.md docs/experiment-template.md
  examples/iteration/example.py examples/iteration/test_example.py
)
for file in "${files[@]}"; do
  if [[ ! -f "$file" || -L "$file" || "$(realpath "$file")" != "$(pwd -P)/$file" ]]; then
    echo "Expected a regular file in the checkout: $file" >&2
    exit 1
  fi
  install -D -m 644 "$file" "$work/$file"
done
(
  cd "$work"
  python3 -I -B examples/iteration/example.py > actual.txt
  diff -u - actual.txt <<'EXPECTED'
Control: 3/5 correct
Candidate: 4/5 correct
Regression: brief_jostle (PASS -> FAIL)
REJECT
EXPECTED
  python3 -I -B - <<'PYTHON'
import unittest

suite = unittest.defaultTestLoader.discover("examples/iteration")
if not suite.countTestCases():
    raise SystemExit("No iteration tests found")
raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
PYTHON
)
if [[ $# -eq 1 ]]; then
  tar -czf "$1" -C "$work" "${files[@]}"
fi
