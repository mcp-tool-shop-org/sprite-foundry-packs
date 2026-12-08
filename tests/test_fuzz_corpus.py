"""Deterministic property and corpus fuzz tests for sprite-foundry-packs."""

from __future__ import annotations

import json
import random

from fuzz.fuzz_sprite_packs import TestOneInput
import gen_previews


CORPUS_SEEDS: tuple[bytes, ...] = (
    b"",
    b"\x00",
    b"\x00../secret\x00albedo",
    b"\x00hero/sub\\evil",
    b"\x00shambler\x00albedo",
    b"\x01not-json",
    b"\x01[]",
    b"\x01\xff\xfe\xfd",
    b"\x01" + json.dumps({"variants": "bad"}).encode("utf-8"),
    b"\x01" + json.dumps({"variants": [{"slug": "../escape", "name": "Bad"}]}).encode("utf-8"),
    b"\x01" + json.dumps({"variants": [{"slug": "hero", "name": "Hero \u2014 Test"}]}).encode("utf-8"),
    b"\x02\x00corrupt-png-bytes",
    b"\x02\x01valid-png-branch-\xe2\x80\x94",
    b"\x03\x00\x00\x00\x00",
    b"\x03\xff\xff\xff\xff",
    b"\x03\x1c\x00\x00\x00",
)


def test_fuzz_corpus_seeds() -> None:
    for seed in CORPUS_SEEDS:
        TestOneInput(seed)


def test_fuzz_deterministic_prng_iterations() -> None:
    rng = random.Random(20261208)
    for _ in range(150):
        size = rng.randint(0, 128)
        payload = rng.randbytes(size)
        TestOneInput(payload)


def test_slug_and_path_traversal_properties() -> None:
    rng = random.Random(42)
    dangerous = ["", ".", "..", "../a", "..\\a", "a/b", "a\\b", "a\x00b", "/abs", "C:\\abs"]
    for bad in dangerous:
        assert gen_previews.is_safe_slug(bad) is False

    alphabet = "abcdefghijklmnopqrstuvwxyz0123456789-_"
    for _ in range(100):
        slug = "".join(rng.choices(alphabet, k=rng.randint(1, 16)))
        if slug not in (".", ".."):
            assert gen_previews.is_safe_slug(slug) is True
