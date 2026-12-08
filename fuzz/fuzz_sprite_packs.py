"""Atheris fuzzing harness for sprite-foundry-packs Python tooling."""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

try:
    import atheris  # type: ignore[import-not-found]
except ImportError:  # pragma: no cover
    atheris = None

if atheris is not None:
    with atheris.instrument_imports():
        from PIL import Image
        import gen_previews
else:
    from PIL import Image
    import gen_previews


def _consume_text(data: bytes) -> str:
    return data.decode("utf-8", errors="replace")


def _fuzz_slug_and_path(data: bytes) -> None:
    text = _consume_text(data)
    mid = len(text) // 2
    slug, layer = text[:mid], text[mid:]
    safe = gen_previews.is_safe_slug(slug)
    with tempfile.TemporaryDirectory() as tmp:
        pack_dir = Path(tmp)
        resolved = gen_previews._resolve_sprite_path(pack_dir, slug, layer)
        if resolved is not None:
            if not safe or not gen_previews.is_safe_slug(layer):
                raise AssertionError(f"Unsafe slug/layer accepted: {slug!r}, {layer!r}")
            assets_root = (pack_dir / "assets").resolve()
            resolved.relative_to(assets_root)


def _fuzz_pack_json_loader(data: bytes) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        pack_dir = Path(tmp)
        (pack_dir / "pack.json").write_bytes(data)
        try:
            variants = gen_previews._load_pack_variants(pack_dir)
        except ValueError:
            return
        for item in variants:
            if not gen_previews.is_safe_slug(item["slug"]):
                raise AssertionError(f"Unsafe slug returned: {item!r}")
            if not isinstance(item["name"], str) or not item["name"]:
                raise AssertionError(f"Invalid variant name returned: {item!r}")


def _fuzz_preview_generation(data: bytes) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        pack_dir = Path(tmp)
        assets_dir = pack_dir / "assets"
        slug = "hero"
        for layer in ("albedo", "normal", "depth"):
            layer_dir = assets_dir / slug / layer
            layer_dir.mkdir(parents=True, exist_ok=True)
            front = layer_dir / "front.png"
            if data and (data[0] & 1):
                # Write a valid small PNG on odd selector bytes to exercise paste path
                im = Image.new("RGBA", (8, 8), (data[0], 120, 200, 255))
                im.save(front)
            else:
                front.write_bytes(data)

        name_raw = _consume_text(data[1:32])
        pack_doc = {
            "name": f"Pack \u2014 {name_raw}",
            "variants": [{"slug": slug, "name": name_raw}],
        }
        (pack_dir / "pack.json").write_text(json.dumps(pack_doc), encoding="utf-8")
        meta = {"title": name_raw, "pack_num": "01"}
        gen_previews.gen_banner(pack_dir, meta)
        gen_previews.gen_lineup(pack_dir, meta)

        for out_name in ("banner.png", "lineup.png"):
            out_path = pack_dir / "previews" / out_name
            with Image.open(out_path) as out_im:
                out_im.load()


def _fuzz_load_font(data: bytes) -> None:
    raw_size = int.from_bytes(data[:4], "little", signed=True) if data else 0
    bounded = max(-1000, min(512, raw_size))
    font = gen_previews.load_font(bounded)
    if font is None:
        raise AssertionError("load_font returned None")


_DISPATCH = (
    _fuzz_slug_and_path,
    _fuzz_pack_json_loader,
    _fuzz_preview_generation,
    _fuzz_load_font,
)


def TestOneInput(data: bytes) -> None:
    """Atheris entrypoint exercising pack parsing, path checks, and preview rendering."""
    if not data:
        return
    handler = _DISPATCH[data[0] % len(_DISPATCH)]
    handler(data[1:])


def main() -> None:
    if atheris is None:
        raise RuntimeError("atheris is required to run the fuzzer")
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()


if __name__ == "__main__":
    main()
