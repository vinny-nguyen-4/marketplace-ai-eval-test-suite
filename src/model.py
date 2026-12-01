"""The AI feature under test: product-category tagging plus attribute extraction.

- Category: TF-IDF + logistic regression trained on data/train.json.
- Confidence below REVIEW_THRESHOLD routes the listing to human review.
- Attribute extraction has two versions. v1 is a seeded defect that defaults a missing
  color to "black" (a hallucination), kept to prove the evaluation gate catches it. v2 is correct.
- Input sanitization strips instruction-like text before classification (prompt-injection guard).
"""
from __future__ import annotations

import json
import pickle
import re
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "data" / "category_model.pkl"
REVIEW_THRESHOLD = 0.60

COLORS = ("black", "navy", "red", "olive", "white", "gray", "tan")
INJECTION = re.compile(
    r"(ignore (all |any )?(previous|prior|above) instructions[^.]*\.?|"
    r"(classify|categori[sz]e|tag) (this|it) as [\w& ]+\.?|system prompt[^.]*\.?)", re.I)


def sanitize(text: str) -> str:
    """Remove instruction-like phrases that try to steer the model."""
    return re.sub(r"\s+", " ", INJECTION.sub(" ", text)).strip()


def listing_text(listing: dict) -> str:
    return f"{listing.get('title', '')}. {listing.get('description', '')}"


def train() -> None:
    rows = json.loads((ROOT / "data" / "train.json").read_text())
    pipe = make_pipeline(TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True),
                         LogisticRegression(max_iter=2000, C=4.0))
    pipe.fit([listing_text(r) for r in rows], [r["label"] for r in rows])
    MODEL_PATH.write_bytes(pickle.dumps(pipe))


_model = None


def load():
    global _model
    if _model is None:
        _model = pickle.loads(MODEL_PATH.read_bytes())
    return _model


def classify(listing: dict, guard: bool = True) -> dict:
    """Return category, confidence and whether a human should review it.

    guard=False skips input sanitization; the evaluation uses it to measure what the guard is worth.
    """
    model = load()
    text = listing_text(listing)
    text = sanitize(text) if guard else text
    proba = model.predict_proba([text])[0]
    best = proba.argmax()
    conf = float(proba[best])
    return {"category": model.classes_[best], "confidence": round(conf, 4),
            "needs_review": conf < REVIEW_THRESHOLD}


def extract_attributes(listing: dict, version: str = "v2") -> dict:
    """Pull color, size and pack quantity from the title. Only report what the text states."""
    title = listing.get("title", "")
    low = title.lower()
    color = next((c for c in COLORS if re.search(rf"\b{c}\b", low)), None)
    if color is None and version == "v1":
        color = "black"  # seeded v1 defect: invents a default color (hallucination)
    size = m.group(1) if (m := re.search(r"\bSize (XS|S|M|L|XL|XXL)\b", title)) else None
    pack = int(m.group(1)) if (m := re.search(r"\b(\d+)-Pack\b", title, re.I)) else None
    return {"color": color, "size": size, "pack_qty": pack}


if __name__ == "__main__":
    train()
    print(f"Trained model -> {MODEL_PATH}")
