import { execFileSync } from 'node:child_process';
import { appendFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';

export function parseTag(tag) {
  if (!tag || tag.length > 255 || /[^a-zA-Z0-9.+-]/.test(tag)) throw new Error('Invalid release tag');
  const match = /^([a-z0-9]+(?:-[a-z0-9]+)*)-v(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-([\w.-]+))?(?:\+([\w.-]+))?$/.exec(tag);
  if (!match) throw new Error('Expected <pack>-v<semver>');
  const [, slug, , , , pre, build] = match;
  if (pre?.split('.').some(id => !id || /^0\d+$/.test(id)) || build?.split('.').includes('')) {
    throw new Error('Invalid version suffix');
  }
  return { tag, slug, version: tag.slice(slug.length + 2), prerelease: Boolean(pre || build) };
}

function git(...args) {
  return execFileSync('git', args, { encoding: 'utf8' }).trim();
}

export function resolvePack(tag, lookup = ref => git('rev-parse', '--verify', ref), selected = git('rev-parse', 'HEAD')) {
  const { slug, version, prerelease } = parseTag(tag);
  const commit = lookup('refs/tags/' + tag + '^{commit}');
  if (!/^[a-f0-9]{40}$/.test(commit)) throw new Error('Invalid release commit');
  if (commit !== selected) throw new Error('Choose the matching tag or commit as the workflow selected ref');
  const dir = 'packages/' + slug;
  const pkg = JSON.parse(git('show', commit + ':' + dir + '/package.json'));
  if (pkg.name !== '@sprite-foundry/' + slug || pkg.version !== version) {
    throw new Error('Pack name or version does not match the tag');
  }
  return { tag, commit, pkg_dir: dir, pkg_name: pkg.name, version, prerelease };
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  const values = resolvePack(process.env.RELEASE_TAG);
  const outputs = Object.entries(values).map(([key, value]) => key + '=' + value);
  appendFileSync(process.env.GITHUB_OUTPUT, outputs.join('\n') + '\n');
}
