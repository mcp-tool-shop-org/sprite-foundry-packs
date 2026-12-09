# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [1.0.1] - 2026-12-08

### Security & Tooling

- OpenSSF Scorecard workflow, supply-chain SHA action pinning, Dependabot configuration, and OpenSSF Best Practices passing badge
- Hardened release and CI workflows with OIDC trusted publishing, draft-first immutable releases, and dependency audits (`pip-audit`, `npm audit`)
- Added Atheris fuzzing harness (`fuzz/fuzz_sprite_packs.py`), path-traversal/PNG validation hardening in `tooling/verify-all.mjs` and `scripts/gen_previews.py`, and regression tests
- Bumped `@sprite-foundry/pirate-raiders-3d-2` to `1.0.1` (`pirate-raiders-3d-2-v1.0.1`)

## [1.0.0] - 2026-03-27

### Added

- Monorepo consolidation of all Sprite Foundry asset packs
- Shared verification tooling (`tooling/verify-all.mjs`)
- pnpm workspace configuration for independent pack publishing

### Packs included

- `@sprite-foundry/undead-patrol-48` v1.0.0 — 8 zombie variants
- `@sprite-foundry/goblin-warband-48` v1.0.1 — 8 goblin variants
- `@sprite-foundry/fantasy-heroes-48` v1.0.1 — 8 hero archetypes
- `@sprite-foundry/fantasy-villains-48` v1.0.1 — 8 villain archetypes
- `@sprite-foundry/pirate-raiders-48` v1.0.0 — 8 pirate archetypes
