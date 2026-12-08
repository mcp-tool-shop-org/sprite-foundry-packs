#!/usr/bin/env python3
"""Generate consistent banner.png and lineup.png for all sprite packs."""

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, UnidentifiedImageError

PACKS_DIR = Path(__file__).parent.parent / "packages"

# Pack metadata for titles
PACK_META = {
    "fantasy-heroes-48": {"title": "Fantasy Heroes", "pack_num": "03"},
    "undead-patrol-48": {"title": "Undead Patrol", "pack_num": "01"},
    "goblin-warband-48": {"title": "Goblin Warband", "pack_num": "02"},
    "fantasy-villains-48": {"title": "Fantasy Villains", "pack_num": "04"},
    "pirate-raiders-48": {"title": "Pirate Raiders", "pack_num": "05"},
    "townsfolk-48": {"title": "Townsfolk", "pack_num": "06"},
    "monster-pack-48": {"title": "Monster Pack", "pack_num": "07"},
}

BG_COLOR = (30, 30, 40)
TEXT_COLOR = (220, 220, 230)
SUB_COLOR = (140, 150, 170)
LABEL_COLOR = (100, 110, 130)

SCALE = 3  # upscale factor for 48px sprites
_NEAREST = Image.Resampling.NEAREST


def is_safe_slug(slug: object) -> bool:
    """Return True if slug is a single, non-empty relative path segment."""
    if not isinstance(slug, str) or not slug:
        return False
    if slug in (".", "..") or "/" in slug or "\\" in slug or "\x00" in slug:
        return False
    return True


def _resolve_sprite_path(pack_dir: Path, slug: str, layer: str) -> Path | None:
    """Resolve a sprite path strictly under pack_dir/assets, or return None if unsafe."""
    if not is_safe_slug(slug) or not is_safe_slug(layer):
        return None
    assets_root = (pack_dir / "assets").resolve()
    candidate = (assets_root / slug / layer / "front.png").resolve()
    try:
        candidate.relative_to(assets_root)
    except ValueError:
        return None
    return candidate


def _load_pack_variants(pack_dir: Path) -> list[dict]:
    """Read and validate pack.json (UTF-8), returning sanitized variant dicts."""
    pack_path = pack_dir / "pack.json"
    try:
        raw_text = pack_path.read_text(encoding="utf-8")
        pack_json = json.loads(raw_text)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"Invalid pack.json in {pack_dir}: {exc}") from exc

    if not isinstance(pack_json, dict):
        raise ValueError(f"pack.json in {pack_dir} must be a JSON object")

    raw_variants = pack_json.get("variants")
    if not isinstance(raw_variants, list):
        raise ValueError(f"pack.json in {pack_dir} must contain a variants list")

    variants: list[dict] = []
    for item in raw_variants:
        if not isinstance(item, dict):
            raise ValueError(f"pack.json variant entry in {pack_dir} must be an object")
        slug = item.get("slug")
        if not is_safe_slug(slug):
            raise ValueError(f"Unsafe or missing variant slug in {pack_dir}: {slug!r}")
        name = item.get("name")
        clean_name = name if isinstance(name, str) and name else slug
        variants.append({"slug": slug, "name": clean_name})
    return variants


def load_font(size: int):
    """Try to load a monospace font, fall back to default."""
    safe_size = max(1, int(size))
    try:
        return ImageFont.truetype("consola.ttf", safe_size)
    except OSError:
        try:
            return ImageFont.truetype("cour.ttf", safe_size)
        except OSError:
            return ImageFont.load_default()


def gen_banner(pack_dir: Path, meta: dict):
    """Generate a 3-row (albedo/normal/depth) banner showing all variants."""
    variants = _load_pack_variants(pack_dir)
    n = len(variants)

    tile = 48
    scaled = tile * SCALE  # 144px per sprite
    pad = 12
    label_w = 70  # left label column
    col_w = scaled + pad
    header_h = 80
    row_label_h = 24
    row_h = scaled + row_label_h + pad

    # Two rows of sprites if > 8, else one row per layer
    cols = max(1, min(n, 8))
    sprite_rows = max(1, (n + 7) // 8)  # 1 or 2 rows of sprites per layer

    width = label_w + cols * col_w + pad
    height = header_h + 3 * (sprite_rows * row_h + 30) + pad

    img = Image.new("RGBA", (width, height), BG_COLOR)
    draw = ImageDraw.Draw(img)

    font_title = load_font(28)
    font_sub = load_font(14)
    font_label = load_font(12)
    font_name = load_font(11)

    # Header
    pack_title = str(meta.get("title") or pack_dir.name)
    pack_num = str(meta.get("pack_num") or "00")
    title = f"{pack_title} \u2014 Pack {pack_num}"
    bbox = draw.textbbox((0, 0), title, font=font_title)
    tw = bbox[2] - bbox[0]
    draw.text(((width - tw) // 2, 12), title, fill=TEXT_COLOR, font=font_title)

    sub = f"{n} Archetypes  |  8 Directions  |  3 Layers  |  48px Pixel Art"
    bbox2 = draw.textbbox((0, 0), sub, font=font_sub)
    sw = bbox2[2] - bbox2[0]
    draw.text(((width - sw) // 2, 48), sub, fill=SUB_COLOR, font=font_sub)

    layers = ["albedo", "normal", "depth"]
    layer_labels = ["Albedo", "Normal", "Depth"]

    y = header_h
    for li, (layer, layer_label) in enumerate(zip(layers, layer_labels, strict=True)):
        # Layer label
        draw.text((8, y + 4), layer_label, fill=LABEL_COLOR, font=font_label)

        for vi, variant in enumerate(variants):
            row_idx = vi // 8
            col_idx = vi % 8
            slug = variant["slug"]

            # Load front sprite
            sprite_path = _resolve_sprite_path(pack_dir, slug, layer)
            if sprite_path is None or not sprite_path.is_file():
                continue

            try:
                with Image.open(sprite_path) as opened:
                    sprite = opened.convert("RGBA").resize((scaled, scaled), _NEAREST)
            except (UnidentifiedImageError, OSError, ValueError):
                continue

            sx = label_w + col_idx * col_w
            sy = y + row_idx * row_h

            img.paste(sprite, (sx, sy), sprite)

            # Variant name label (only on albedo layer)
            if li == 0:
                name = variant["name"]
                if len(name) > 12:
                    name = name[:11] + "\u2026"
                draw.text((sx, sy + scaled + 2), name, fill=LABEL_COLOR, font=font_name)

        y += sprite_rows * row_h + 30

    # Save
    out = pack_dir / "previews" / "banner.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    print(f"  banner: {out} ({img.size[0]}x{img.size[1]})")


def gen_lineup(pack_dir: Path, meta: dict):
    """Generate a single-row lineup of all variant front albedos, upscaled 4x."""
    variants = _load_pack_variants(pack_dir)
    n = len(variants)

    tile = 48
    scale = 4
    scaled = tile * scale  # 192px
    pad = 16

    width = max(pad * 2 + scaled, n * (scaled + pad) + pad)
    height = scaled + pad * 2

    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))

    for vi, variant in enumerate(variants):
        slug = variant["slug"]
        sprite_path = _resolve_sprite_path(pack_dir, slug, "albedo")
        if sprite_path is None or not sprite_path.is_file():
            continue

        try:
            with Image.open(sprite_path) as opened:
                sprite = opened.convert("RGBA").resize((scaled, scaled), _NEAREST)
        except (UnidentifiedImageError, OSError, ValueError):
            continue

        x = pad + vi * (scaled + pad)
        img.paste(sprite, (x, pad), sprite)

    out = pack_dir / "previews" / "lineup.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    print(f"  lineup: {out} ({img.size[0]}x{img.size[1]})")


def main():
    for pack_slug, meta in PACK_META.items():
        pack_dir = PACKS_DIR / pack_slug
        if not pack_dir.exists():
            print(f"SKIP: {pack_slug} not found")
            continue
        print(f"=== {meta['title']} ===")
        gen_banner(pack_dir, meta)
        gen_lineup(pack_dir, meta)


if __name__ == "__main__":
    main()
