# governance-rulesets

MuleSoft API Governance rulesets (AMF Validation Profile 1.0) for MCP servers and A2A agents. Each folder is one
ruleset, named after its Exchange asset id, and is self-contained: run its checks from inside the folder.

| Folder | Checks | Target | Status |
| --- | --- | --- | --- |
| [`mcp-server-safety/`](mcp-server-safety/) | Declared auth, tool side-effect and reach hints, closed tool inputs | MCP server manifests | Published in P4A |
| [`mcp-server-usability/`](mcp-server-usability/) | Tools, resources and prompts are named and described for agents | MCP server manifests | Published in P4A |
| [`a2a-agent-card-conformance/`](a2a-agent-card-conformance/) | A2A v1.0 Agent Card mandatory-field conformance | A2A v1.0 Agent Cards | Local and CI only |
| [`a2a-agent-safety/`](a2a-agent-safety/) | Safety checks for A2A v1.0 Agent Cards | A2A v1.0 Agent Cards | Local and CI only |

The A2A rulesets are not in the P4A catalog. Hosted API Governance validates `agent-metadata.json` and not the
Agent Card, so they only run locally and in CI.

## Run the checks

```bash
cd mcp-server-safety          # or any folder
scripts/check.sh
```

The A2A folders need governance plugin 1.1.4 or later. Set `ANYPOINT_CLI` to a CLI that has it; see the
Development section of each A2A README.

Each folder has its own `ruleset.yaml`, `exchange.json`, `fixtures/`, `scripts/`, `icon.png` and `CHANGELOG.md`.
Contributor and agent guidance lives in [`CLAUDE.md`](CLAUDE.md).
