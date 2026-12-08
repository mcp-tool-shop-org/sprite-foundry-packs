"""Tests for real sprite packs and preview generation tooling."""

from __future__ import annotations

import json
from pathlib import Path
import shutil

from PIL import Image
import pytest

import gen_previews


REPO_ROOT = Path(__file__).resolve().parent.parent
PACKAGES_DIR = REPO_ROOT / "packages"


def test_all_packs_have_valid_utf8_manifests_and_safe_slugs() -> None:
    pack_files = sorted(PACKAGES_DIR.glob("*/pack.json"))
    assert len(pack_files) == 14
    for pack_file in pack_files:
        variants = gen_previews._load_pack_variants(pack_file.parent)
        assert len(variants) >= 16
        for variant in variants:
            assert gen_previews.is_safe_slug(variant["slug"])
            assert variant["name"]


def test_pack_meta_entries_exist_in_packages() -> None:
    for slug in gen_previews.PACK_META:
        assert (PACKAGES_DIR / slug / "pack.json").is_file()


def test_gen_banner_and_lineup_on_real_utf8_pack_copy(tmp_path: Path) -> None:
    src_pack = PACKAGES_DIR / "undead-patrol-48"
    dst_pack = tmp_path / "undead-patrol-48"
    shutil.copytree(src_pack / "assets", dst_pack / "assets")
    shutil.copy2(src_pack / "pack.json", dst_pack / "pack.json")

    meta = gen_previews.PACK_META["undead-patrol-48"]
    gen_previews.gen_banner(dst_pack, meta)
    gen_previews.gen_lineup(dst_pack, meta)

    banner = dst_pack / "previews" / "banner.png"
    lineup = dst_pack / "previews" / "lineup.png"
    assert banner.is_file()
    assert lineup.is_file()
    with Image.open(banner) as b_im, Image.open(lineup) as l_im:
        assert b_im.mode == "RGBA"
        assert l_im.mode == "RGBA"
        assert b_im.size[0] > 0 and b_im.size[1] > 0
        assert l_im.size[0] > 0 and l_im.size[1] > 0


def test_gen_previews_rejects_traversal_and_handles_corrupt_or_empty(tmp_path: Path) -> None:
    bad_pack = tmp_path / "bad-pack"
    bad_pack.mkdir()
    (bad_pack / "pack.json").write_text(
        json.dumps({"variants": [{"slug": "../escape", "name": "Bad"}]}),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="Unsafe"):
        gen_previews.gen_banner(bad_pack, {"title": "Bad", "pack_num": "00"})

    empty_pack = tmp_path / "empty-pack"
    empty_pack.mkdir()
    (empty_pack / "pack.json").write_text(json.dumps({"variants": []}), encoding="utf-8")
    gen_previews.gen_banner(empty_pack, {})
    gen_previews.gen_lineup(empty_pack, {})
    assert (empty_pack / "previews" / "banner.png").is_file()
    assert (empty_pack / "previews" / "lineup.png").is_file()
