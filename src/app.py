"""Mock marketplace integration service (the system under test).

Endpoints
  GET  /health
  POST /v1/listings        JSON listing  -> 201 tagged listing
  POST /v1/listings/xml    XML listing   -> 201 tagged listing (same contract as JSON)
  GET  /v1/listings/{id}   -> 200 / 404

Listings are stored in a SQL database (SQLite here; DB_PATH env var) so tests can validate
results with SQL queries.
"""
from __future__ import annotations

import os
import sqlite3
import xml.etree.ElementTree as ET
from contextlib import closing

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field, ValidationError

from model import classify, extract_attributes

DB_PATH = os.environ.get("DB_PATH", "listings.db")
app = FastAPI(title="Marketplace Integration Service (mock)")

SCHEMA = """
CREATE TABLE IF NOT EXISTS listings (
    listing_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    marketplace  VARCHAR(20)  NOT NULL,
    external_id  VARCHAR(40)  NOT NULL,
    title        VARCHAR(200) NOT NULL,
    price        DECIMAL(10,2) NOT NULL,
    category     VARCHAR(40)  NOT NULL,
    confidence   DECIMAL(5,4) NOT NULL,
    needs_review INTEGER      NOT NULL,
    color        VARCHAR(20),
    size         VARCHAR(5),
    pack_qty     INTEGER,
    UNIQUE (marketplace, external_id)
)"""


class ListingIn(BaseModel):
    marketplace: str = Field(pattern="^(Amazon|Walmart|Shopify)$")
    external_id: str = Field(min_length=1, max_length=40)
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(default="", max_length=2000)
    price: float = Field(gt=0)


def db() -> sqlite3.Connection:
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute(SCHEMA)
    return con


def to_out(row: sqlite3.Row) -> dict:
    return {"listing_id": row["listing_id"], "marketplace": row["marketplace"], "external_id": row["external_id"],
            "title": row["title"], "price": row["price"], "category": row["category"],
            "confidence": row["confidence"], "needs_review": bool(row["needs_review"]),
            "attributes": {"color": row["color"], "size": row["size"], "pack_qty": row["pack_qty"]}}


def save(listing: ListingIn) -> dict:
    data = listing.model_dump()
    tag, attrs = classify(data), extract_attributes(data)
    with closing(db()) as con:
        try:
            cur = con.execute(
                "INSERT INTO listings (marketplace, external_id, title, price, category, confidence, needs_review, "
                "color, size, pack_qty) VALUES (?,?,?,?,?,?,?,?,?,?)",
                (data["marketplace"], data["external_id"], data["title"], data["price"], tag["category"],
                 tag["confidence"], int(tag["needs_review"]), attrs["color"], attrs["size"], attrs["pack_qty"]))
            con.commit()
        except sqlite3.IntegrityError:
            raise HTTPException(409, "Listing already exists for this marketplace and external_id")
        row = con.execute("SELECT * FROM listings WHERE listing_id = ?", (cur.lastrowid,)).fetchone()
    return to_out(row)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/v1/listings", status_code=201)
def create_json(listing: ListingIn) -> dict:
    return save(listing)


@app.post("/v1/listings/xml", status_code=201)
async def create_xml(request: Request) -> dict:
    body = await request.body()
    try:
        root = ET.fromstring(body)
    except ET.ParseError:
        raise HTTPException(400, "Malformed XML")
    if root.tag != "listing":
        raise HTTPException(400, "Root element must be <listing>")
    fields = {child.tag: (child.text or "") for child in root}
    try:
        listing = ListingIn(**fields)
    except ValidationError as e:
        raise HTTPException(422, e.errors(include_url=False, include_context=False))
    return save(listing)


@app.get("/v1/listings/{listing_id}")
def get_listing(listing_id: int) -> dict:
    with closing(db()) as con:
        row = con.execute("SELECT * FROM listings WHERE listing_id = ?", (listing_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "Listing not found")
    return to_out(row)
