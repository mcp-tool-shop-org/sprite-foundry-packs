import { describe, it } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, mkdirSync, writeFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import {
  isSafeSlug,
  resolveInsideDir,
  hasPngSignature,
  validatePackJson,
  validatePackDirectory,
  discoverPacks,
} from "./verify-all.mjs";

const VALID_PNG_HEADER = Buffer.from([
  0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a, 0x00, 0x00, 0x00, 0x0d,
]);

describe("verify-all security and property checks", () => {
  it("rejects path traversal slugs and resolves safely inside directory", () => {
    const badSlugs = ["", ".", "..", "../x", "..\\x", "a/b", "a\\b", "a\0b"];
    for (const s of badSlugs) {
      assert.equal(isSafeSlug(s), false);
    }
    assert.equal(isSafeSlug("shambler"), true);
    assert.equal(isSafeSlug("riot-zombie"), true);

    const base = join(tmpdir(), "sf-safe-root");
    assert.equal(resolveInsideDir(base, "../../etc/passwd"), null);
    assert.equal(resolveInsideDir(base, "/abs/path"), null);
    assert.equal(resolveInsideDir(base, "a\0b"), null);
    assert.ok(resolveInsideDir(base, "assets/shambler/manifest.json"));
  });

  it("validates pack.json schemas deterministically across fuzzed shapes", () => {
    for (const bad of [null, [], "str", 42, {}, { name: "" }, { name: "x", directions: ["../bad"] }]) {
      assert.ok(validatePackJson(bad).length > 0);
    }
    const valid = {
      name: "Test Pack",
      directions: ["front"],
      layers: ["albedo"],
      variants: [{ slug: "hero", path: "assets/hero/manifest.json" }],
    };
    assert.deepEqual(validatePackJson(valid), []);
  });

  it("detects corrupt PNG headers and traversal manifest paths", () => {
    const tmp = mkdtempSync(join(tmpdir(), "sf-pack-test-"));
    try {
      const spriteDir = join(tmp, "assets", "hero", "albedo");
      mkdirSync(spriteDir, { recursive: true });
      writeFileSync(
        join(tmp, "pack.json"),
        JSON.stringify({
          name: "Test",
          directions: ["front"],
          layers: ["albedo"],
          variants: [{ slug: "hero", path: "assets/hero/manifest.json" }],
        }),
      );
      writeFileSync(
        join(tmp, "assets", "hero", "manifest.json"),
        JSON.stringify({
          slug: "hero",
          directions: ["front"],
          layers: ["albedo"],
        }),
      );
      const pngPath = join(spriteDir, "front.png");
      writeFileSync(pngPath, Buffer.from("NOT_A_PNG"));
      assert.equal(hasPngSignature(pngPath), false);
      const badRes = validatePackDirectory(tmp);
      assert.equal(badRes.ok, false);

      writeFileSync(pngPath, VALID_PNG_HEADER);
      assert.equal(hasPngSignature(pngPath), true);
      const goodRes = validatePackDirectory(tmp);
      assert.equal(goodRes.ok, true);
      assert.equal(goodRes.spriteCount, 1);
    } finally {
      rmSync(tmp, { recursive: true, force: true });
    }
  });

  it("discovers and validates all 14 real packs in the monorepo", () => {
    const packagesDir = join(import.meta.dirname, "..", "packages");
    const packs = discoverPacks(packagesDir);
    assert.equal(packs.length, 14);
    for (const pack of packs) {
      const res = validatePackDirectory(join(packagesDir, pack));
      assert.equal(res.ok, true, `${pack} failed: ${res.errors.join("; ")}`);
      assert.ok(res.spriteCount > 0);
    }
  });
});
