# sprite-foundry-packs: how it works

Mapped at 2026-12-08 from commit bd6a205 by Atlas 1.28.0.

## What this is

21 parts, mostly images (6651 files); code in Python (4), JavaScript (3), CSS (2), TypeScript (2) and Astro (1). Work enters through 4 doors; the busiest is CI, which reaches 4 parts. It publishes a package to npm, chosen by the tag. It deploys a site to GitHub Pages.

## What changed since 2026-12-05 (f3eca2b)

- tests now imports fuzz.
- CI's push trigger now also names `fuzz/**`, `pyproject.toml`, `scripts/**`, `tests/**` and `uv.lock`.
- CI now also runs tests/ and tooling/verify-all.test.mjs.
- CI now also checks fuzz/ and scripts/.
- And 1 more change to a door.
- LICENSE is now read by pyproject.toml.
- README.md is now read by pyproject.toml.
- packages/ is now also read by tests/test_packs_and_scripts.py.
- And 5 more new writers and readers of places.
- fuzz is a new part, drawn from `fuzz/**`.
- tests is a new part, drawn from `tests/**`.
- 9 files added and 8 changed content, across 6 parts.

## What comes in

1. **CI.** On a pull request; on a push to main touching 14 paths; or by hand. Runs tooling/verify-all.mjs, tooling/verify-all.test.mjs and tests/; checks fuzz/ and scripts/.
2. **Deploy site to GitHub Pages.** On a push to main touching 2 paths; or by hand. Runs site/astro.config.mjs and site/src/.
3. **OpenSSF Scorecard.** On a `branch_protection_rule` event; on a schedule (`37 6 * * 5`), Friday at 06:37 UTC; or by hand. Runs no file this map can see.
4. **Release.** When a tag matching `*-v[0-9]*.[0-9]*.[0-9]*` is pushed; or by hand. Runs no file this map can see.

## What happens through CI

1. The workflow runs tests/ in tests and tooling/verify-all.mjs and tooling/verify-all.test.mjs in tooling; it checks fuzz/ in fuzz and scripts/ in scripts.

## Who reads the results

CI writes nothing this map can see.

## The other doors

**Deploy site to GitHub Pages** runs site/astro.config.mjs and site/src/, and deploys the site.

**OpenSSF Scorecard** runs no file this map can see and uploads a SARIF report to code scanning.

**Release** runs no file this map can see, creates a GitHub release, uploads dist-tarballs/* and files named at run time to the release, and publishes a package to npm, chosen by the tag, (on a run by hand, only with dry_run false).

## What breaks what

- **fuzz** is imported only from tests, by 1 part (tests), and sits on the path of 1 door.

## What tends to change together

No two source files changed together often enough to name.

Window: 180 days; a pair counts from 3 shared commits, since the window holds fewer than 30 qualifying commits.

## What no test touches

- **scripts** is imported by no test.

## Written but never read

No place this map can see is written, so none goes unread.

## Helpers that look duplicated

No two parts export a helper that looks alike.

## Generated, never hand-edited

Nothing in this repository writes to a tracked place this map can see.

## Hand-authored

People write .github/, packages/fantasy-heroes-48/, packages/fantasy-heroes-hd/, packages/fantasy-villains-48/, packages/fantasy-villains-hd/, packages/goblin-warband-48/, packages/goblin-warband-hd/, packages/monster-pack-48/, packages/pirate-raiders-3d-2/, packages/pirate-raiders-3d/, packages/pirate-raiders-48/, packages/pirate-raiders-hd/, packages/townsfolk-48/, packages/townsfolk-hd/, packages/undead-patrol-48/, the repository root and site/; 1 write with a path built at run time may land here.

## Where to start

.github/workflows/ci.yml → tooling/verify-all.mjs

Read those in order to follow one pull request end to end.

## What this map cannot see

- 4 imports could not be resolved: `fuzz/fuzz_sprite_packs.py` imports `gen_previews`, which is no module on its import path and no declared dependency, twice; `tests/test_fuzz_corpus.py` imports `gen_previews`, which is no module on its import path and no declared dependency; `tests/test_packs_and_scripts.py` imports `gen_previews`, which is no module on its import path and no declared dependency.
- 1 write uses a path built at run time and is not named here.
- Statistics confidence is low: fewer than 30 qualifying commits in the window, and fewer than 25 source files reach 10 revisions.

Regenerate with `npx --yes @dogfood-lab/atlas map`.
