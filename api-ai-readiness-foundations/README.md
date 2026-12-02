# API AI Readiness Foundations

OpenAPI 3.x governance checks for response coverage. Derived from the Foundational Compliance and
Developer Experience signals of the [Jentic API AI Readiness Framework](https://github.com/jentic/api-ai-readiness-framework)
(Apache-2.0, source pinned at commit `30ee65a`, spec version 1.0.0).

**This is not the framework's score.** The framework's scoring (dimension weights, the harmonic
mean, gating caps and readiness levels) needs its own scorer and is not reproduced here. This
ruleset only reports individual findings.

## Rules

| Rule | Severity | Why | Fix |
| --- | --- | --- | --- |
| `operation-has-success-response` | Warning | Agents and client generators need a declared success shape. | Add a 2XX response such as 200 or 201. |
| `operation-has-client-error-response` | Warning | Agents need documented client errors to recover from bad input or missing auth. | Document a 4XX response, such as 400, 401, 403 or 404. |
| `operation-has-server-error-response` | Info | Documented server errors help consumers plan for failures. Recommended, not required. | Document a 5XX response, such as 500 or 503. |
| `operation-has-default-response` | Info | A `default` response covers status codes that are not listed. | Add a `default` response describing the error shape. |

## Jentic framework mapping

Derived from the [Jentic API AI Readiness Framework](https://github.com/jentic/api-ai-readiness-framework) (JAIRF), spec version 1.0.0, pinned at commit `30ee65a`. JAIRF is licensed under Apache-2.0 and asks for attribution, which this section provides.

JAIRF is a specification only. It defines **38 signals** in **6 dimensions** and **3 groups**, and has no rule IDs. This ruleset covers the part of the **FDX** group (Foundational Compliance and Developer Experience & Tooling Compatibility) that can be checked statically on an OpenAPI definition.

### Rule to signal

| Rule | JAIRF signal | Dimension |
| --- | --- | --- |
| `operation-has-success-response` | `response_coverage` | Developer Experience & Tooling Compatibility (DXJ) |
| `operation-has-client-error-response` | `response_coverage` | DXJ |
| `operation-has-server-error-response` | `response_coverage` | DXJ |
| `operation-has-default-response` | `response_coverage` | DXJ |

The framework asks that an API indicate *meaningful success and error responses*. This ruleset splits that one signal into four findings so teams can see which class of response is missing.

### Interpretations

- JAIRF measures response coverage as a ratio across operations. A ruleset reports per-operation findings instead, so the severities are a choice made here: success and client error are warnings, server error and `default` are info.
- No rule is a violation. JAIRF treats these as coverage, not hard gates.

### Covered by the platform, not by rules

| JAIRF signal | Where it's handled |
| --- | --- |
| `spec_validity`, `resolution_completeness` | Exchange rejects a spec that fails to parse or has an unresolved `$ref` at publish time, so it never reaches governance. |
| `example_validity` | An example that doesn't match its schema is reported as a parser warning (`example-validation-error`) when you validate locally with `anypoint-cli-v4 governance:api:validate`. It doesn't fail hosted conformance, and a validation profile can't hook parser results to raise it. |

### Not covered, and why

| JAIRF signal | Reason |
| --- | --- |
| `example_density` | Deferred until the AMF example path is verified on OpenAPI payloads. |
| `structural_integrity` (object schemas without `properties`, numeric bounds, enum types, discriminators, circular references) | Deferred. The schema node class isn't exposed in the API domain on plugin 1.1.4. |
| `doc_clarity`, `descriptive_richness`, `intent_legibility` and other LLM-based signals | Need LLM judgment, not static checks. |
| `lint_results`, `tooling_readiness` | Need external tooling. |
| `complexity_comfort` | Needs corpus-level counts. |

### What is not reproduced

The framework's **score**: dimension weights, the harmonic mean, gating caps and readiness levels. A ruleset can report findings but cannot compute them. Use the framework's own scorer for a score.

The sibling rulesets cover the remaining groups: [Agent Experience](../api-ai-readiness-agent-experience/) (AIRU) and [Trust](../api-ai-readiness-trust/) (TSD).

## Pairs with

- [API AI Readiness Agent Experience](../api-ai-readiness-agent-experience/): descriptions, operationIds, string constraints, error format and rate limits.
- [API AI Readiness Trust](../api-ai-readiness-trust/): HTTPS, auth strength and mutating-operation security.

## Requirements

- Anypoint CLI governance plugin 1.1.4 or later.
- Fixtures use `classifier: http` in `exchange.json`. An unknown classifier silently falls back to legacy mode and reports no findings.

## Test

```bash
scripts/fixtures.py    # regenerate fixtures/bad from fixtures/good
scripts/check.sh       # lint, authoring, dialect, good (0 findings), each bad (exactly its rule)
```

Each `fixtures/bad/<rule-id>` removes one response from the good spec, so it must trigger only its rule.

## Limitations

- Warnings and info are advisory. Only `violation` results make an API nonconformant, and this ruleset has none.
- Operations are matched by their declared responses, not by path semantics, so an intentionally response-less operation still gets findings.
