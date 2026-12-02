# Changelog

## 1.0.0 (2026-12-02)

- Initial release, derived from the Jentic API AI Readiness Framework (pinned at 30ee65a):
  `server-url-uses-https`, `server-url-no-credentials`, `mutating-operation-has-security` (violation);
  `http-auth-scheme-not-weak`, `api-key-not-in-query`, `oauth-flow-not-deprecated` (warning);
  `operation-has-tags`, `api-has-external-docs` (info).
- Not covered: secrets in examples or defaults, intent-aware sensitivity, PII handling, OWASP posture, and discovery files outside the definition.
