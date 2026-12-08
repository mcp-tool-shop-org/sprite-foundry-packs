# Security Policy

## Supported Versions

| Version | Supported |
|---------|-----------|
| 1.0.x   | Yes       |
| < 1.0   | No        |

## Reporting a Vulnerability

Email: **64996768+mcp-tool-shop@users.noreply.github.com**

Or use GitHub's private vulnerability reporting on this repository:
[Report a vulnerability](https://github.com/mcp-tool-shop-org/sprite-foundry-packs/security/advisories/new).

Include:
- Description of the vulnerability
- Steps to reproduce
- Version affected
- Potential impact

### Response timeline

| Action | Target |
|--------|--------|
| Acknowledge report | 48 hours |
| Assess severity | 7 days |
| Release fix / coordinated disclosure | 30 days target (90 days max SLA) |

## Scope

This repository contains **static image assets** (PNG sprite sheets and JSON manifests) plus local verification and preview-generation tooling (`tooling/verify-all.mjs`, `scripts/gen_previews.py`).

- **Data touched:** PNG image files and JSON manifests read from disk
- **No runtime code in published packs** — no install scripts, no postinstall hooks, no runtime dependencies
- **No network egress** — assets are consumed locally by game engines
- **No secrets handling** — does not read, store, or transmit credentials
- **No telemetry** is collected or sent
