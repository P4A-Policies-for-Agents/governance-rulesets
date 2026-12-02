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

## Framework mapping

| Rule | JAIRF signal |
| --- | --- |
| `operation-has-success-response`, `-client-error-`, `-server-error-`, `operation-has-default-response` | `response_coverage` (FC/DXJ) |

Not covered here, and why:
- `spec_validity`, `resolution_completeness`, `example_validity`: the platform parse and built-in checks already cover them.
- `example_density`: deferred until the AMF example path is verified on OpenAPI payloads.
- `structural_integrity` (object schemas without `properties`, numeric bounds, enum types, discriminators, circular references): deferred. The schema node class is not exposed in the api-spec domain on plugin 1.1.4.
- LLM-based signals (`doc_clarity`, `descriptive_richness`, `intent_legibility`, …), external tooling signals (`lint_results`, `tooling_readiness`), and corpus-level signals (`complexity_comfort`): not statically checkable.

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
