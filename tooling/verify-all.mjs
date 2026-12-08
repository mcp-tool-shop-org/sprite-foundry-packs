#!/usr/bin/env node
/**
 * Verify all sprite packs in the monorepo.
 * Validates pack/manifest structure, PNG headers, and runs each pack's verify script.
 */
import { readdirSync, existsSync, readFileSync, statSync, openSync, readSync, closeSync } from "node:fs";
import { join, resolve, sep, isAbsolute } from "node:path";
import { execSync } from "node:child_process";
import { pathToFileURL } from "node:url";

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

/**
 * Return true when slug is a single safe path segment.
 * @param {unknown} slug
 * @returns {boolean}
 */
export function isSafeSlug(slug) {
  if (typeof slug !== "string" || slug.length === 0) {
    return false;
  }
  if (slug === "." || slug === ".." || slug.includes("/") || slug.includes("\\") || slug.includes("\0")) {
    return false;
  }
  return true;
}

/**
 * Resolve relPath inside baseDir and ensure it does not escape baseDir.
 * @param {string} baseDir
 * @param {unknown} relPath
 * @returns {string | null}
 */
export function resolveInsideDir(baseDir, relPath) {
  if (typeof relPath !== "string" || relPath.length === 0 || relPath.includes("\0") || isAbsolute(relPath)) {
    return null;
  }
  const root = resolve(baseDir);
  const target = resolve(root, relPath);
  if (target === root || target.startsWith(root + sep)) {
    return target;
  }
  return null;
}

/**
 * Check whether a file begins with the 8-byte PNG signature.
 * @param {string} filePath
 * @returns {boolean}
 */
export function hasPngSignature(filePath) {
  let fd;
  try {
    fd = openSync(filePath, "r");
    const buf = Buffer.alloc(8);
    const bytesRead = readSync(fd, buf, 0, 8, 0);
    return bytesRead === 8 && buf.equals(PNG_MAGIC);
  } catch {
    return false;
  } finally {
    if (fd !== undefined) {
      closeSync(fd);
    }
  }
}

/**
 * Validate parsed pack.json object and return list of human-readable errors.
 * @param {unknown} packObj
 * @returns {string[]}
 */
export function validatePackJson(packObj) {
  const errors = [];
  if (!packObj || typeof packObj !== "object" || Array.isArray(packObj)) {
    return ["pack.json must be a JSON object"];
  }
  if (typeof packObj.name !== "string" || packObj.name.trim().length === 0) {
    errors.push("pack.json missing non-empty name");
  }
  if (!Array.isArray(packObj.directions) || packObj.directions.length === 0) {
    errors.push("pack.json missing non-empty directions array");
  } else if (!packObj.directions.every(isSafeSlug)) {
    errors.push("pack.json directions must be safe path segments");
  }
  if (!Array.isArray(packObj.layers) || packObj.layers.length === 0) {
    errors.push("pack.json missing non-empty layers array");
  } else if (!packObj.layers.every(isSafeSlug)) {
    errors.push("pack.json layers must be safe path segments");
  }
  if (!Array.isArray(packObj.variants) || packObj.variants.length === 0) {
    errors.push("pack.json missing non-empty variants array");
    return errors;
  }
  for (let i = 0; i < packObj.variants.length; i += 1) {
    const variant = packObj.variants[i];
    if (!variant || typeof variant !== "object" || Array.isArray(variant)) {
      errors.push(`variants[${i}] must be an object`);
      continue;
    }
    if (!isSafeSlug(variant.slug)) {
      errors.push(`variants[${i}] has unsafe or missing slug`);
    }
    if (typeof variant.path !== "string" || variant.path.length === 0) {
      errors.push(`variants[${i}] missing manifest path`);
    }
  }
  return errors;
}

/**
 * Validate a single pack directory's pack.json, variant manifests, and PNG files.
 * @param {string} packDir
 * @returns {{ ok: boolean, errors: string[], spriteCount: number }}
 */
export function validatePackDirectory(packDir) {
  const errors = [];
  let spriteCount = 0;
  const packJsonPath = join(packDir, "pack.json");
  let packObj;
  try {
    packObj = JSON.parse(readFileSync(packJsonPath, "utf8"));
  } catch (err) {
    return { ok: false, errors: [`Failed to parse pack.json: ${err.message}`], spriteCount: 0 };
  }

  const packErrors = validatePackJson(packObj);
  if (packErrors.length > 0) {
    return { ok: false, errors: packErrors, spriteCount: 0 };
  }

  for (const variant of packObj.variants) {
    const manifestPath = resolveInsideDir(packDir, variant.path);
    if (!manifestPath || !existsSync(manifestPath)) {
      errors.push(`Missing or unsafe manifest for ${variant.slug}: ${variant.path}`);
      continue;
    }
    let manifest;
    try {
      manifest = JSON.parse(readFileSync(manifestPath, "utf8"));
    } catch (err) {
      errors.push(`Invalid manifest JSON for ${variant.slug}: ${err.message}`);
      continue;
    }
    if (!manifest || typeof manifest !== "object" || Array.isArray(manifest)) {
      errors.push(`Manifest for ${variant.slug} must be a JSON object`);
      continue;
    }

    const variantDir = resolve(manifestPath, "..");
    const dirs = Array.isArray(manifest.directions)
      ? manifest.directions
      : Array.isArray(manifest.render_contract?.direction_order)
        ? manifest.render_contract.direction_order
        : packObj.directions;

    if (!Array.isArray(dirs) || dirs.length === 0 || !dirs.every(isSafeSlug)) {
      errors.push(`Invalid directions in manifest for ${variant.slug}`);
      continue;
    }

    if (manifest.layers && !Array.isArray(manifest.layers) && typeof manifest.layers === "object") {
      for (const d of dirs) {
        for (const [layer, pattern] of Object.entries(manifest.layers)) {
          if (typeof pattern !== "string") {
            errors.push(`Invalid layer pattern ${layer} in ${variant.slug}`);
            continue;
          }
          const relSprite = pattern.replace("{direction}", d);
          const spritePath = resolveInsideDir(variantDir, relSprite);
          if (!spritePath || !existsSync(spritePath) || !hasPngSignature(spritePath)) {
            errors.push(`Missing or invalid PNG: ${variant.slug}/${relSprite}`);
          } else {
            spriteCount += 1;
          }
        }
      }
    } else {
      const layers = Array.isArray(manifest.layers) ? manifest.layers : packObj.layers;
      if (!Array.isArray(layers) || !layers.every(isSafeSlug)) {
        errors.push(`Invalid layers for ${variant.slug}`);
        continue;
      }
      for (const l of layers) {
        for (const d of dirs) {
          const relSprite = `${l}/${d}.png`;
          const spritePath = resolveInsideDir(variantDir, relSprite);
          if (!spritePath || !existsSync(spritePath) || !hasPngSignature(spritePath)) {
            errors.push(`Missing or invalid PNG: ${variant.slug}/${relSprite}`);
          } else {
            spriteCount += 1;
          }
        }
      }
    }
  }

  return { ok: errors.length === 0, errors, spriteCount };
}

/**
 * Discover sorted pack directories under packagesDir.
 * @param {string} packagesDir
 * @returns {string[]}
 */
export function discoverPacks(packagesDir) {
  if (!existsSync(packagesDir)) {
    return [];
  }
  return readdirSync(packagesDir)
    .filter((d) => {
      const full = join(packagesDir, d);
      return statSync(full).isDirectory() && existsSync(join(full, "pack.json"));
    })
    .sort();
}

/**
 * Validate all packs and execute each pack's npm verify script.
 * @param {string} packagesDir
 * @param {{ runNpmVerify?: boolean }} [options]
 * @returns {{ total: number, failed: number }}
 */
export function runVerifyAll(packagesDir, { runNpmVerify = true } = {}) {
  const packs = discoverPacks(packagesDir);
  let failed = 0;

  for (const pack of packs) {
    const dir = join(packagesDir, pack);
    process.stdout.write(`\n  ${pack} ... `);
    const structural = validatePackDirectory(dir);
    if (!structural.ok) {
      process.stdout.write("FAIL\n");
      for (const err of structural.errors.slice(0, 10)) {
        console.error(err);
      }
      failed += 1;
      continue;
    }
    if (runNpmVerify) {
      try {
        execSync("npm run verify", { cwd: dir, stdio: "pipe" });
      } catch (e) {
        process.stdout.write("FAIL\n");
        console.error(e.stderr?.toString() || e.message);
        failed += 1;
        continue;
      }
    }
    process.stdout.write(`OK (${structural.spriteCount} sprites)\n`);
  }

  console.log(`\n${packs.length} packs checked, ${failed} failed.`);
  return { total: packs.length, failed };
}

if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  const packagesDir = join(import.meta.dirname, "..", "packages");
  const { failed } = runVerifyAll(packagesDir);
  process.exit(failed > 0 ? 1 : 0);
}
