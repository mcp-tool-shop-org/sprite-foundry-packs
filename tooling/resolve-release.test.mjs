import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { parseTag, resolvePack } from './resolve-release.mjs';

test('resolve only the declared pack at the selected Git commit', () => {
  const head = execFileSync('git', ['rev-parse', 'HEAD'], { encoding: 'utf8' }).trim();
  const dir = 'packages/townsfolk-hd';
  const pkg = JSON.parse(readFileSync(dir + '/package.json', 'utf8'));
  const tag = 'townsfolk-hd-v' + pkg.version;
  const result = resolvePack(tag, ref => {
    assert.equal(ref, 'refs/tags/' + tag + '^{commit}');
    return head;
  });
  assert.equal(result.pkg_name, pkg.name);
  assert.equal(result.pkg_dir, dir);
  assert.equal(result.commit, head);
  assert.throws(() => resolvePack(tag, () => head, '0'.repeat(40)), /selected ref/);
  assert.throws(() => resolvePack('townsfolk-hd-v9999.0.0', () => head), /does not match/);
});

test('validate the entire slug and version before any tag lookup', () => {
  const result = parseTag('pirate-raiders-3d-2-v1.2.3-rc.1+build.9');
  assert.equal(result.slug, 'pirate-raiders-3d-2');
  assert.equal(result.version, '1.2.3-rc.1+build.9');
  assert.equal(result.prerelease, true);
  for (const tag of ['', 'unknown', 'two words-v1.0.0', 'nested/name-v1.0.0', 'pack-v1.02.0',
    'pack-v1.0.0-alpha..2', 'pack-v1.0.0-01', 'pack-v1.0.0\n']) {
    let called = false;
    assert.throws(() => resolvePack(tag, () => { called = true; }));
    assert.equal(called, false);
  }
});
