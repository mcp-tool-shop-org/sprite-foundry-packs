# Contributing to sprite-foundry-packs

Contributions to `sprite-foundry-packs` are welcome. Keep changes scoped, deterministic, and free of secrets or local home paths.

## Development Setup

Requirements:
- Node.js 22+
- Python 3.11 or 3.12 (`requires-python = ">=3.11"`)
- [`uv`](https://docs.astral.sh/uv/) for locked Python environment management

```bash
git clone https://github.com/mcp-tool-shop-org/sprite-foundry-packs.git
cd sprite-foundry-packs
uv sync --frozen --group dev --group ci
```

## Linting, Testing, and Verification

Run all verification checks before opening a pull request:

```bash
uv run ruff check .
uv run pytest -W error
uv run pip-audit --strict .
node --test tooling/verify-all.test.mjs
node tooling/verify-all.mjs
```

If you edit `site/`:

```bash
cd site
npm ci
npm audit --audit-level=high
npm run build
```

If you add or reorganize top-level directories, update `atlas/boundaries.yaml` and verify:

```bash
npx --yes @dogfood-lab/atlas@1.28.0 check
```

## Fuzzing

The Python preview-generation and pack-manifest parsing helpers have an Atheris fuzz target in `fuzz/fuzz_sprite_packs.py` alongside deterministic corpus and property tests in `tests/test_fuzz_corpus.py`.

```bash
uv run pytest -W error tests/test_fuzz_corpus.py
```

## Security and Privacy Rules

- **Never commit secrets or local home paths:** Do not commit tokens, credentials, or personal filesystem paths.
- **Keep `uv.lock` and `site/package-lock.json` in sync** with any dependency updates.
- **Report vulnerabilities privately:** See [SECURITY.md](SECURITY.md) or open a [private security advisory](https://github.com/mcp-tool-shop-org/sprite-foundry-packs/security/advisories/new).

## Pull Request Process

1. Branch from `main` and keep changes focused on a single concern.
2. Add or update tests in `tests/` or `tooling/` for bug fixes and new behavior.
3. Ensure `ruff check .`, `pytest -W error`, `node --test`, `node tooling/verify-all.mjs`, `atlas check`, and all GitHub Actions checks pass cleanly.
