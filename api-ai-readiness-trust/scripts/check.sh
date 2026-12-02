#!/usr/bin/env bash
# Test suite for this ruleset. Run from anywhere: scripts/check.sh
# Prints PASS lines; exits 1 with a FAIL line on the first failed assertion.
set -euo pipefail
cd "$(dirname "$0")/.."

RULESET=ruleset.yaml
CLI=anypoint-cli-v4

fail() { printf 'FAIL: %s\n' "$*" >&2; exit 1; }
pass() { printf 'PASS: %s\n' "$*"; }

# Rule IDs listed under a top-level severity key (violation|warning|info).
severity_ids() {
  awk -v key="$1:" '$0 == key { on = 1; next } /^[^ ]/ { on = 0 } on && /^  - / { print $2 }' "$RULESET"
}

# Rule IDs defined directly under `validations:`.
defined_ids() {
  awk '/^validations:/ { on = 1; next } /^[^ ]/ { on = 0 } on && /^  [a-z0-9-]+:$/ { sub(":", "", $1); print $1 }' "$RULESET"
}

# CLI severity label for a rule ID (Violation|Warning|Info); fails if unlisted.
expected_severity() {
  local sev
  for sev in violation warning info; do
    if severity_ids "$sev" | grep -qx "$1"; then
      case $sev in violation) echo Violation ;; warning) echo Warning ;; info) echo Info ;; esac
      return 0
    fi
  done
  return 1
}

# Sorted "<rule-id>:<Severity>" lines for one fixture project.
findings() {
  local out
  out=$("$CLI" governance:api:validate "$1" --rulesets "$RULESET" --no-collectMetrics 2>&1) || true
  grep -q '^Conforms:' <<<"$out" || fail "$1: validator did not run:"$'\n'"$out"
  if grep -q 'example-validation-error' <<<"$out"; then
    fail "$1: fixture fails the OpenAPI schema (example-validation-error):"$'\n'"$out"
  fi
  if grep -qE 'falling back to legacy mode|Legacy project descriptor' <<<"$out"; then
    fail "$1: validator ran in legacy mode, not OpenAPI (check exchange.json classifier):"$'\n'"$out"
  fi
  local parsed reported raw
  parsed=$(awk '/^Constraint: / { n = split($2, a, "/"); id = a[n] } /^Severity: / { print id ":" $2; id = "" }' <<<"$out" | sort)
  # Guard against output the awk does not understand: every result must be parsed.
  reported=$(sed -n 's/^Number of results: //p' <<<"$out")
  raw=$(grep -cE '^[[:space:]-]*Constraint:' <<<"$out" || true)
  [ "$(grep -c . <<<"$parsed" || true)" = "${reported:-0}" ] && [ "$raw" = "${reported:-0}" ] \
    || fail "$1: parsed findings do not match 'Number of results: ${reported:-0}':"$'\n'"$out"
  [ -z "$parsed" ] || printf '%s\n' "$parsed"
}

lint() {
  local listed dup
  [ "$(grep -m1 -v '^[[:space:]]*$' "$RULESET")" = '#%Validation Profile 1.0' ] \
    || fail "first non-blank line must be '#%Validation Profile 1.0'"
  grep -qE '^profile: .+' "$RULESET" || fail "missing non-empty 'profile:' name"
  listed=$({ severity_ids violation; severity_ids warning; severity_ids info; } | sort)
  [ -n "$listed" ] || fail "no rules listed under violation/warning/info"
  dup=$(uniq -d <<<"$listed")
  [ -z "$dup" ] || fail "rules listed more than once: $dup"
  [ "$listed" = "$(defined_ids | sort)" ] || fail "severity lists and validations: keys differ"
  [ "$(wc -c <"$RULESET")" -lt 524288 ] || fail "$RULESET is larger than 512 KB"
  pass "tier-1 lint"
}

echo "CLI: $("$CLI" --version) / $("$CLI" plugins --core | grep governance-plugin)"

lint

out=$("$CLI" governance:ruleset:validate-authoring "$RULESET" 2>&1) || true
grep -qx 'Ruleset is valid' <<<"$out" || fail "validate-authoring reported problems:"$'\n'"$out"
pass "validate-authoring (Ruleset is valid)"

out=$("$CLI" governance:ruleset:validate "$RULESET" --no-collectMetrics 2>&1) || true
grep -q 'Ruleset conforms with Dialect' <<<"$out" || fail "dialect validation:"$'\n'"$out"
pass "dialect validate"

got=$(findings fixtures/good)
[ -z "$got" ] || fail "fixtures/good should have 0 findings, got:"$'\n'"$got"
pass "fixtures/good: 0 findings"

for id in $(defined_ids); do
  [ -d "fixtures/bad/$id" ] || fail "rule $id has no fixtures/bad/$id fixture (run scripts/fixtures.py)"
done

for dir in fixtures/bad/*/; do
  id=$(basename "$dir")
  sev=$(expected_severity "$id") || fail "fixtures/bad/$id: no rule named $id in $RULESET"
  want="$id:$sev"
  got=$(findings "$dir")
  [ "$got" = "$want" ] || fail "fixtures/bad/$id: expected exactly:"$'\n'"$want"$'\n'"got:"$'\n'"${got:-<none>}"
  pass "fixtures/bad/$id -> $want"
done

echo "ALL CHECKS PASSED"
