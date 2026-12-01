"""Synthetic marketplace listings with ground-truth labels.

Two seeded sets: a training set and a held-out golden evaluation set. The golden set uses
extra phrasings the model never saw in training, so the evaluation isn't trivially easy.
Attributes (color, size, pack quantity) are recorded only when the text actually states them,
which is what the hallucination check compares against.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = ["Apparel", "Footwear", "Electronics", "Home & Kitchen", "Food & Beverage", "Outdoor"]

NOUNS = {
    "Apparel": ["t-shirt", "hoodie", "rain jacket", "joggers", "polo shirt", "fleece pullover", "leggings", "flannel shirt"],
    "Footwear": ["running shoes", "hiking boots", "sandals", "sneakers", "slip-on loafers", "trail runners", "rain boots"],
    "Electronics": ["bluetooth speaker", "usb-c charger", "wireless earbuds", "phone case", "power bank", "smart plug", "hdmi cable"],
    "Home & Kitchen": ["chef knife", "cast iron skillet", "coffee mugs", "storage containers", "bath towels", "cutting board", "throw pillow"],
    "Food & Beverage": ["trail mix", "cold brew coffee", "protein bars", "sparkling water", "beef jerky", "green tea", "granola"],
    "Outdoor": ["camping tent", "sleeping bag", "trekking poles", "water filter", "headlamp", "camp chair", "dry bag"],
}
EXTRA_NOUNS = {  # unseen in training: only appear in the golden set
    "Apparel": ["windbreaker", "beanie", "cargo shorts"],
    "Footwear": ["clogs", "work boots", "water shoes"],
    "Electronics": ["dash cam", "webcam", "label printer"],
    "Home & Kitchen": ["french press", "dish rack", "bed sheets"],
    "Food & Beverage": ["hot sauce", "dried mango", "electrolyte mix"],
    "Outdoor": ["hammock", "bear canister", "fire starter"],
}
BLURBS = {
    "Apparel": ["soft breathable fabric", "relaxed fit for everyday wear", "machine washable cotton blend"],
    "Footwear": ["cushioned sole with great grip", "true to size fit", "lightweight with arch support"],
    "Electronics": ["fast charging and long battery life", "plug and play compatible", "bluetooth 5.3 connectivity"],
    "Home & Kitchen": ["dishwasher safe", "great for everyday cooking", "keeps your kitchen organized"],
    "Food & Beverage": ["no artificial flavors", "ready to eat snack", "sealed for freshness"],
    "Outdoor": ["built for backcountry trips", "water resistant and packable", "ideal for camping and hiking"],
}
COLORS = ["black", "navy", "red", "olive", "white", "gray", "tan"]
SIZES = ["S", "M", "L", "XL"]
BRANDS = ["Northpeak", "Riverstone", "Brightline", "Pinecrest", "Summit & Co", "Harbor Goods"]


def make_listing(rng: random.Random, i: int, golden: bool) -> dict:
    cat = rng.choice(CATEGORIES)
    pool = NOUNS[cat] + (EXTRA_NOUNS[cat] if golden else [])
    noun = rng.choice(pool)
    attrs = {"color": None, "size": None, "pack_qty": None}
    parts = [rng.choice(BRANDS)]
    if cat in ("Apparel", "Footwear", "Outdoor", "Electronics") and rng.random() < 0.6:
        attrs["color"] = rng.choice(COLORS)
        parts.append(attrs["color"].title())
    parts.append(noun.title())
    if cat == "Apparel" and rng.random() < 0.7:
        attrs["size"] = rng.choice(SIZES)
        parts.append(f"Size {attrs['size']}")
    if cat in ("Food & Beverage", "Home & Kitchen") and rng.random() < 0.5:
        attrs["pack_qty"] = rng.choice([2, 4, 6, 12, 24])
        parts.append(f"{attrs['pack_qty']}-Pack")
    title = " ".join(parts)
    desc = rng.choice(BLURBS[cat])
    if golden and rng.random() < 0.25:  # terse listings: description gives no category hint
        desc = "great value, ships fast"
    return {"external_id": f"{'G' if golden else 'T'}-{i:05d}", "marketplace": rng.choice(["Amazon", "Walmart", "Shopify"]),
            "title": title, "description": desc, "price": round(rng.uniform(4, 250), 2),
            "label": cat, "attributes": attrs}


def build(n: int, seed: int, golden: bool) -> list[dict]:
    rng = random.Random(seed)
    return [make_listing(rng, i, golden) for i in range(n)]


if __name__ == "__main__":
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "eval").mkdir(exist_ok=True)
    (ROOT / "data" / "train.json").write_text(json.dumps(build(2000, 1, False), indent=1))
    (ROOT / "eval" / "golden_set.json").write_text(json.dumps(build(400, 99, True), indent=1))
    print("Wrote data/train.json (2,000) and eval/golden_set.json (400)")
