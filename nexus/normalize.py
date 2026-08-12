"""Ingredient alias map + fuzzy-ish normalization for cross-brand SKUs."""

from __future__ import annotations

import re
import unicodedata
from typing import Optional

# Canonical keys used across the Think9 portfolio in this PoC.
CANONICAL_INGREDIENTS: dict[str, dict] = {
    "shea_butter": {
        "display": "Shea Butter (Unrefined)",
        "aliases": [
            "shea butter",
            "unrefined shea",
            "butyrospermum parkii",
            "shea butter unrefined",
            "organic shea butter",
        ],
        "category": "butter",
    },
    "niacinamide": {
        "display": "Niacinamide (Vitamin B3)",
        "aliases": ["niacinamide", "nicotinamide", "vitamin b3", "niacinamide 99%"],
        "category": "active",
    },
    "hyaluronic_acid": {
        "display": "Hyaluronic Acid (Low MW)",
        "aliases": [
            "hyaluronic acid",
            "ha",
            "sodium hyaluronate",
            "low mw ha",
            "hyaluronic",
        ],
        "category": "active",
    },
    "coconut_oil": {
        "display": "Virgin Coconut Oil",
        "aliases": [
            "coconut oil",
            "vco",
            "virgin coconut oil",
            "cold pressed coconut oil",
            "organic coconut oil",
        ],
        "category": "oil",
    },
    "tea_tree_oil": {
        "display": "Tea Tree Essential Oil",
        "aliases": ["tea tree", "tea tree oil", "melaleuca", "tteo"],
        "category": "essential_oil",
    },
    "aloe_vera": {
        "display": "Aloe Vera Concentrate 10x",
        "aliases": ["aloe", "aloe vera", "aloe vera gel", "aloe concentrate", "aloe 10x"],
        "category": "botanical",
    },
    "zinc_oxide": {
        "display": "Non-Nano Zinc Oxide",
        "aliases": ["zinc oxide", "zno", "non-nano zinc", "non nano zinc oxide"],
        "category": "mineral",
    },
    "glass_jar_50ml": {
        "display": "Amber Glass Jar 50ml",
        "aliases": [
            "50ml amber jar",
            "amber glass jar 50ml",
            "glass jar 50",
            "50 ml jar amber",
            "amber jar 50ml",
        ],
        "category": "packaging",
    },
    "pump_bottle_100ml": {
        "display": "PET Pump Bottle 100ml",
        "aliases": [
            "100ml pump bottle",
            "pet pump 100",
            "pump bottle 100ml",
            "100 ml pet pump",
        ],
        "category": "packaging",
    },
    "kraft_mailer": {
        "display": "Kraft Mailer Box (M)",
        "aliases": ["kraft mailer", "mailer box", "shipping box m", "kraft box medium"],
        "category": "packaging",
    },
}


def _normalize_text(text: str) -> str:
    text = unicodedata.normalize("NFKD", text or "")
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s%+x.-]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text


def resolve_ingredient(raw_name: str) -> Optional[tuple[str, str]]:
    """Map a free-text ingredient/SKU name to (canonical_key, display_name)."""
    norm = _normalize_text(raw_name)
    if not norm:
        return None

    # Exact alias match first
    for key, meta in CANONICAL_INGREDIENTS.items():
        for alias in meta["aliases"]:
            if _normalize_text(alias) == norm:
                return key, meta["display"]

    # Substring / containment match
    best: Optional[tuple[str, str, int]] = None
    for key, meta in CANONICAL_INGREDIENTS.items():
        for alias in meta["aliases"]:
            a = _normalize_text(alias)
            if a in norm or norm in a:
                score = len(a)
                if best is None or score > best[2]:
                    best = (key, meta["display"], score)
    if best:
        return best[0], best[1]
    return None


def display_name(key: str) -> str:
    return CANONICAL_INGREDIENTS.get(key, {}).get("display", key)
