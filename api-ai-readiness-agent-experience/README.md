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

## Jentic framework mapping

Derived from the [Jentic API AI Readiness Framework](https://github.com/jentic/api-ai-readiness-framework) (JAIRF), spec version 1.0.0, pinned at commit `30ee65a`. JAIRF is licensed under Apache-2.0 and asks for attribution, which this section provides.

JAIRF is a specification only. It defines **38 signals** in **6 dimensions** and **3 groups**, and has no rule IDs. This ruleset covers the part of the **AIRU** group (AI-Readiness & Agent Experience, and Agent Usability) that can be checked statically on an OpenAPI definition.

### Rule to signal

| Rule | JAIRF signal | What the framework measures |
| --- | --- | --- |
| `api-has-description` | `description_coverage` | Descriptive completeness across objects that have a `description` field |
| `operation-has-description` | `description_coverage` | same |
| `parameter-has-description` | `description_coverage` | same |
| `operation-has-summary` | `summary_coverage` | Presence of concise summaries on objects that have a `summary` field |
| `operation-id-present` | `opid_quality` (coverage) | `operationId` coverage |
| `operation-id-camel-case` | `opid_quality` (casing) | Casing consistency |
| `string-schema-constrained` | `type_specificity` | Richness of datatype modelling |
| `error-response-uses-problem-json` | `error_standardization` | Structured error formats (RFC 9457 / 7807) |
| `operation-declares-rate-limit-response` | `policy_presence` | SLA, rate-limit or policy metadata |

All nine rules map to signals of the **AI-Readiness & Agent Experience (ARAX)** dimension. No rule maps to an **Agent Usability (AU)** signal yet. Those signals are either deferred or need judgment a ruleset can't provide (see below).

### Interpretations

The framework leaves several terms undefined, so these are choices made here:

- **Casing.** JAIRF rewards one *dominant* casing across the whole document. A ruleset can't measure a dominant style, so this one picks camelCase. Edit the pattern for another convention.
- **Policy metadata.** JAIRF doesn't define it, so a declared `429 Too Many Requests` response is used.
- **Strong types.** "Strong" and "weak" types aren't defined, so a string counts as constrained when it has any of `format`, `enum`, `pattern` or `maxLength`.
- **Severity.** JAIRF scores these as coverage ratios. Per-object findings can't be a ratio, so presence checks report warnings and style checks report info. None is a violation.

### Not covered, and why

| JAIRF signal | Reason |
| --- | --- |
| `opid_quality` uniqueness | Deferred. The framework's uniqueness formula is garbled in the spec. |
| Schema-property descriptions | Deferred. Object-schema properties aren't exposed to rules on plugin 1.1.4. |
| `pagination`, `hypermedia_support`, `navigation` | Deferred. JAIRF doesn't define how to detect collections or paginated responses. |
| `intent_legibility`, `distinctiveness`, `tool_calling_alignment`, the intent-aware part of `safety` | Need LLM or embedding judgment. |
| `complexity_comfort`, `ai_semantic_surface` | Need corpus-level counts or Arazzo inputs. |

### What is not reproduced

The framework's **score**: dimension weights, the harmonic mean, gating caps and readiness levels. A ruleset can report findings but cannot compute them. Use the framework's own scorer for a score.

The sibling rulesets cover the remaining groups: [Foundations](../api-ai-readiness-foundations/) (FDX) and [Trust](../api-ai-readiness-trust/) (TSD).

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
