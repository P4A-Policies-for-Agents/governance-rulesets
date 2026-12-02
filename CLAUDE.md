# governance-rulesets

One repo holding four MuleSoft API Governance rulesets (AMF Validation Profile 1.0), one folder each, named after
its Exchange asset id. They are submitted to the P4A catalog. Each folder is a self-contained ruleset: its own
`ruleset.yaml`, `exchange.json`, `fixtures/`, `scripts/`, `icon.png` and `CHANGELOG.md`.

| Folder | What it is | P4A status |
| --- | --- | --- |
| `mcp-server-safety/` | Safety checks for MCP server manifests. | Published (`7f80e728-…`) |
| `mcp-server-usability/` | Checks that MCP tools, resources and prompts are easy for agents to use. | Published (`5843ecb5-…`) |
| `a2a-agent-card-conformance/` | A2A v1.0 Agent Card REQUIRED-field conformance. Holds the A2A spec and plan. | Local and CI only |
| `a2a-agent-safety/` | Safety checks for A2A v1.0 Agent Cards. | Local and CI only |

## Workflow

- Use the `governance-*` skills in `.claude/skills/`. They are symlinks into `../governance-ruleset-skills/`.
- **We never publish to Exchange.** Adopters deploy approved rulesets from P4A into their own orgs.
- Submitting to P4A needs explicit human approval for each submission, and only after that folder's
  `scripts/check.sh` passes.
- Bump `version` in the folder's `exchange.json` for every rule change. Exchange versions are immutable.
  Each folder versions independently.

## Commands

```bash
cd mcp-server-safety && scripts/check.sh          # also mcp-server-usability
cd a2a-agent-safety && ANYPOINT_CLI=~/.cache/p4a-a2a-cli/node_modules/.bin/anypoint-cli-v4 scripts/check.sh   # also a2a-agent-card-conformance
```

`check.sh` runs validate-authoring plus every fixture, and takes a few minutes per folder.
`scripts/publish-examples.sh` and `cleanup-examples.sh` publish and remove **fixture assets** in a
business group for hosted testing. They don't publish the ruleset. Run them only with explicit approval.

## Repo conventions

- Commit from the repo root, not from inside a folder. Commit only the folder you changed when possible.
- Tags are `<folder>/vX.Y.Z`, for example `mcp-server-safety/v1.0.0`.
- Run `scripts/check.sh` from inside the folder you changed.
- P4A `repoUrl` for a ruleset is `https://github.com/P4A-Policies-for-Agents/governance-rulesets/tree/main/<folder>`.
- Fixtures reference their sibling folder's `fixtures/good` through `SIBLING_GOOD`. Keep those paths relative.

## MCP domain gotchas (plugin 1.1.4 or later)

- **Fixtures** are project folders holding `mcp-metadata.json` and an `exchange.json` with
  `"classifier": "mcp-metadata"`, `"descriptorVersion": "1.0.0"` and `"main": "mcp-metadata.json"`.
  With `classifier: mcp`, the CLI silently falls back to legacy mode and reports nothing useful.
- The manifest is checked against a JSON schema. Schema mistakes show up as `example-validation-error`
  results, which are not rule findings. For example, `securitySchemes` entries are OpenAPI-style, such as `{type: http, scheme: bearer}`.
- **Element fields use `mcp.*` paths** (for example `mcp.description`). Plugin 1.1.x renamed them from `core.*`,
  and the 1.0.x line doesn't evaluate these rulesets correctly. Only manifest-root fields stay `core.*`
  (`core.securitySchemes`, `core.transport`, `core.tools`, `core.resources`, `core.prompts`).
  `scripts/check.sh` enforces this.
- **Declare `prefixes: { mcp: http://anypoint.com/vocabs/mcp# }`.** Without it the validator panics
  at runtime, and neither static check catches the omission. `check.sh` enforces it too.
- Per-parameter rules are **not expressible** on plugin 1.1.x. The MCP model exposes an input schema's
  `properties` only as an opaque `dynamic` value, and inline `rego` breaks MCP validation.
  Re-check this on each plugin upgrade.
- **Known authoring findings.** `validate-authoring` reports one known error, `Invalid targetClass: core.encodes`,
  on the manifest-root rules. Its MCP metadata is stale. `mcp-server-safety` also has one known warning
  (`in` on `mcp.additionalProperties`, which is intentional). `check.sh` pins both counts and fails on anything else.
- Static checks don't prove a rule works. Every rule needs a bad fixture that triggers **only** that rule.

## A2A v1 gotchas (plugin 1.1.4 or later)

- **Hosted governance can't see the card.** For `type=agent` assets it validates `agent-metadata.json` (`{platform, protocol}`), not the Agent Card (probed 2026-10-09). The card rules then false-positive or stay inert, so these two rulesets are local and CI only. Don't submit them to P4A.
- `classifier: a2a-v1-card` is only parsed by plugin ≥ 1.1.4. The global CLI is too old. Use the pinned install in
  either A2A folder's README "Development" section and set `ANYPOINT_CLI`.
- The card is a generic graph. Fields are `core.<jsonName>`, and each nested object's class is
  `core.<jsonKey>` (`core.skills`, `core.oauth2SecurityScheme`, …). The project node is
  `api.Project` (`catalog.classifier`, `api.contract / doc.encodes` → card root).
- `core.encodes`, `core.provider`, `core.capabilities` and `core.flows` collide with MCP manifests
  and v0.3 cards. Guard card-level rules on `api.Project` with `if: catalog.classifier in
  [a2a-v1-card]`. Those findings have no source range.
- Flat paths aggregate across elements. Use per-element `targetClass` instead.
  `validate-authoring` has no A2A domain and rejects those targetClasses. `check.sh` allowlists the expected
  ones (`AUTHORING_ALLOWED_CLASSES`). `governance:ruleset:validate` accepts them.
- Nested `propertyConstraints` under an `api.Project` path breaks every document.
- `in:` ignores missing values, so pair it with `minCount: 1`.
- snake_case aliases are accepted and not normalized, so camelCase rules are needed.
- **Compact IRIs can't contain `_`.** `core.icon_url` makes the validator panic (check.sh reports
  it as legacy mode). Declare a prefix whose namespace ends with the alias's leading words
  (`snakeIcon: http://a.ml/vocabularies/core#icon_`) and write `snakeIcon.url`.
- A rule with N failing paths reports N results.
- `governance:api:validate` logs in to Anypoint. An occasional 401 is transient; rerun.
