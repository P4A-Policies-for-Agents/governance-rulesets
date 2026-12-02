# API AI Readiness Agent Experience

OpenAPI 3.x governance checks for how easily an AI agent can understand and call an API.
Derived from the AI-Readiness & Agent Experience (ARAX) and Agent Usability (AU) signals of the
[Jentic API AI Readiness Framework](https://github.com/jentic/api-ai-readiness-framework)
(Apache-2.0, source pinned at commit `30ee65a`, spec version 1.0.0).

**This is not the framework's score.** The framework's scoring (dimension weights, the harmonic
mean, gating caps and readiness levels) needs its own scorer and is not reproduced here. This
ruleset only reports individual findings.

## Rules

| Rule | Severity | Why | Fix |
| --- | --- | --- | --- |
| `api-has-description` | Warning | Agents read the API description to decide whether it fits a task. | Add `info.description`. |
| `operation-has-summary` | Warning | Tool generators use the summary as the tool title. | Add a short `summary` naming the action. |
| `operation-has-description` | Warning | Agents need to know what an operation does and its side effects. | Add a `description`. |
| `parameter-has-description` | Warning | Without one, an agent has to guess what to send. Also applies to response headers. | Add a `description` to the parameter. |
| `operation-id-present` | Warning | Tool generators use the operationId as the tool name. | Add an `operationId`. |
| `operation-id-camel-case` | Info | Consistent casing makes tool names predictable. | Rename to camelCase, such as `listPets`. |
| `string-schema-constrained` | Info | A free-form string gives no hint about valid values. | Add a `format`, `enum`, `pattern` or `maxLength`. |
| `error-response-uses-problem-json` | Info | A standard error shape lets agents parse failures. Only 4XX and 5XX responses that declare a body are checked. | Return `application/problem+json` (RFC 9457). |
| `operation-declares-rate-limit-response` | Info | Agents need to know when to back off and retry. | Declare a `429` response. |

## Framework mapping

| Rule | JAIRF signal |
| --- | --- |
| `api-has-description`, `operation-has-description`, `parameter-has-description` | `description_coverage` |
| `operation-has-summary` | `summary_coverage` |
| `operation-id-present`, `operation-id-camel-case` | `opid_quality` (coverage, casing) |
| `string-schema-constrained` | `type_specificity` |
| `error-response-uses-problem-json` | `error_standardization` |
| `operation-declares-rate-limit-response` | `policy_presence` |

Interpretations: the framework leaves several of these terms undefined.
- **Casing:** JAIRF rewards one *dominant* casing across the document, which a ruleset cannot measure. This ruleset picks camelCase; edit the pattern for another convention.
- **Policy metadata:** JAIRF does not define it, so the standard 429 response is used.
- **Strong types:** "strong" and "weak" types are not defined, so a string counts as constrained when it has any of format, enum, pattern or maxLength.

Not covered here, and why:
- `opid_quality` uniqueness, schema-property descriptions, `pagination` and `hypermedia_support`/`navigation`: deferred. JAIRF does not define how to detect collections or paginated responses, and these rules were not verified against the AMF model.
- `intent_legibility`, `distinctiveness`, `tool_calling_alignment`, the intent-aware part of `safety`: need LLM or embedding judgment.
- `complexity_comfort` and `ai_semantic_surface`: need corpus-level counts or Arazzo inputs.

## Pairs with

- [API AI Readiness Foundations](../api-ai-readiness-foundations/): response coverage.
- [API AI Readiness Trust](../api-ai-readiness-trust/): HTTPS, auth strength and mutating-operation security.

## Requirements

- Anypoint CLI governance plugin 1.1.4 or later.
- Fixtures use `classifier: http` in `exchange.json`. An unknown classifier silently falls back to legacy mode and reports no findings.

## Test

```bash
scripts/fixtures.py    # regenerate fixtures/bad from fixtures/good
scripts/check.sh       # lint, authoring, dialect, good (0 findings), each bad (exactly its rule)
```

Each `fixtures/bad/<rule-id>` is the good spec with one text replacement, so it must trigger only its rule.

## Limitations

- Warnings and info are advisory. Only `violation` results make an API nonconformant, and this ruleset has none.
- `string-schema-constrained` checks every string schema, including array items and nested properties, so large APIs can produce many info findings.
