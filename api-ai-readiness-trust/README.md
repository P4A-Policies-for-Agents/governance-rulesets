# API AI Readiness Trust

OpenAPI 3.x governance checks for whether an AI agent can call an API safely. Derived from the
Security (SEC) and AI Discoverability (AID) signals of the
[Jentic API AI Readiness Framework](https://github.com/jentic/api-ai-readiness-framework)
(Apache-2.0, source pinned at commit `30ee65a`, spec version 1.0.0).

**This is not the framework's score.** The framework's scoring (dimension weights, the harmonic
mean, gating caps and readiness levels) needs its own scorer and is not reproduced here. This
ruleset only reports individual findings.

## Rules

| Rule | Severity | Why | Fix |
| --- | --- | --- | --- |
| `server-url-uses-https` | Violation | Tokens and data sent over plain HTTP can be read or changed. | Use `https://`. Plain http is allowed only for localhost, 127.0.0.x, `.internal`/`.local`/`.cluster` hosts and relative URLs. |
| `server-url-no-credentials` | Violation | Credentials in a server URL are published with the definition and copied into every client. | Remove `user:password@` and declare a security scheme. |
| `mutating-operation-has-security` | Violation | Agents that can change data without credentials can be abused. | Declare `security` at the top level or on the operation, and don't override it with `security: []`. |
| `http-auth-scheme-not-weak` | Warning | basic, digest, OAuth 1.0, scram-sha-1 and negotiate are rated below 0.5. | Use bearer (preferably JWT), OAuth 2.0 or OpenID Connect. |
| `api-key-not-in-query` | Warning | Keys in query strings leak through logs, proxies and history. | Set `in: header` (or cookie). |
| `oauth-flow-not-deprecated` | Warning | The implicit and password flows are deprecated. | Use authorizationCode with PKCE, or clientCredentials. |
| `operation-has-tags` | Info | Tags let catalogs and tool routers group operations by domain. | Add a domain tag. |
| `api-has-external-docs` | Info | Agents follow the link for context the definition can't hold. | Add top-level `externalDocs`. |

## Framework mapping

| Rule | JAIRF signal |
| --- | --- |
| `server-url-uses-https` | `transport_security` |
| `server-url-no-credentials` | `secret_hygiene` (server URLs only) |
| `mutating-operation-has-security` | `auth_coverage` (HTTP-method part) |
| `http-auth-scheme-not-weak`, `api-key-not-in-query`, `oauth-flow-not-deprecated` | `auth_strength`: every entry scored below 0.5 |
| `operation-has-tags` | `domain_tagging` |
| `api-has-external-docs` | `registry_signals` (externalDocs indicator) |

Interpretations: the framework does not fix these thresholds or rules, so these are choices made here.
- **Weak schemes:** `auth_strength` is an average of scheme scores. This ruleset turns it into per-scheme findings, flagging every scheme the table scores below 0.5.
- **Internal hosts:** the `transport_security` exclusions are matched on the host name. Hosts flagged `x-internal`, `dev`, `sandbox` or `mock` are still checked.
- **Sensitive operations:** `auth_coverage` infers them from the HTTP method, the wording, PII and admin actions. This ruleset uses the method alone.

Not covered here, and why:
- `secret_hygiene` beyond server URLs: secrets in examples, defaults and descriptions need a secret scanner.
- `sensitive_handling` (PII), `owasp_posture`: these need PII detection or external tooling.
- The `registry_signals` indicators llms.txt, APIs.json and MCP: they live outside the definition.
- `descriptive_richness`, `intent_phrasing`, `workflow_context`: these need LLM judgment or Arazzo inputs.
- The framework's SEC gating tables disagree with each other (HTTP ×0.8 in one, ×0.5 in another). Gates are not reproduced.

## Pairs with

- [API AI Readiness Foundations](../api-ai-readiness-foundations/): response coverage.
- [API AI Readiness Agent Experience](../api-ai-readiness-agent-experience/): descriptions, operationIds, string constraints, error format and rate limits.

## Requirements

- Anypoint CLI governance plugin 1.1.4 or later.
- Fixtures use `classifier: http` in `exchange.json`. An unknown classifier silently falls back to legacy mode and reports no findings.

## Test

```bash
scripts/fixtures.py    # regenerate fixtures/bad from fixtures/good
scripts/check.sh       # lint, authoring, dialect, good (0 findings), each bad (exactly its rule)
```

Each `fixtures/bad/<rule-id>` is the good spec with one text replacement, so it must trigger only its rule.
The good fixture includes an `http://localhost` server, which proves the internal-host exclusion.

## Limitations

- `mutating-operation-has-security` passes an operation whose requirement list includes an empty alternative (`- {}`), meaning optional authentication.
- `http-auth-scheme-not-weak` matches common casings only (basic, Basic, BASIC). HTTP scheme names are case-insensitive.
- Security schemes are checked even when no operation uses them, matching the framework's "all defined schemes" average.
- A templated server URL such as `{scheme}://api.example.com` is reported by `server-url-uses-https`, because the variable's default isn't evaluated.
