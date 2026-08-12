"""Ingest Agent — parse unstructured vendor quotes from email / chat / PDF text."""

from __future__ import annotations

import re
import uuid
from pathlib import Path
from typing import Iterable

from nexus.models import VendorQuote, utcnow
from nexus.normalize import resolve_ingredient


PRICE_PATTERNS = [
    # ₹420/kg, Rs. 420 per kg, INR 420/kg, 420 INR/kg
    re.compile(
        r"(?:₹|rs\.?|inr)\s*([0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?)\s*(?:/|per)\s*(?:kg|kilogram)",
        re.I,
    ),
    re.compile(
        r"([0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?)\s*(?:₹|rs\.?|inr)\s*(?:/|per)\s*(?:kg|kilogram)",
        re.I,
    ),
    re.compile(
        r"(?:₹|rs\.?|inr)\s*([0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?)\s*(?:/|per)\s*(?:unit|pc|pcs|piece)",
        re.I,
    ),
    re.compile(
        r"([0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?)\s*(?:₹|rs\.?|inr)\s*(?:/|per)\s*(?:unit|pc|pcs|piece)",
        re.I,
    ),
]

MOQ_PATTERN = re.compile(
    r"moq[:\s]*([0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?)\s*(kg|units?|pcs?|pieces?)?",
    re.I,
)
LEAD_PATTERN = re.compile(
    r"(?:lead\s*time|delivery|ships?\s*in)[:\s]*([0-9]+)\s*(?:-|to)?\s*([0-9]+)?\s*days?",
    re.I,
)
VENDOR_PATTERN = re.compile(
    r"(?:from|vendor|supplier|seller|co\.|pvt\.?\s*ltd\.?)[:\s\-]*([A-Za-z0-9 &.\-]+)",
    re.I,
)
CERT_PATTERN = re.compile(
    r"\b(ISO\s*9001|GMP|organic|FSSAI|REACH|cruelty[- ]free|COA)\b", re.I
)


def _parse_number(raw: str) -> float:
    return float(raw.replace(",", ""))


def _slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")[:40]


def _detect_source(path: Path) -> str:
    name = path.name.lower()
    if "chat" in name or "whatsapp" in name:
        return "chat"
    if "email" in name or "mail" in name:
        return "email"
    if "pdf" in name:
        return "pdf"
    return "document"


def _guess_item_name(text: str) -> str:
    # Prefer lines like "Item: ..." or "Product: ..."
    for pat in [
        re.compile(r"(?:item|product|material|sku)\s*[:\-]\s*(.+)", re.I),
        re.compile(r"(?:quoting for|quote for|regarding)\s+(.+)", re.I),
    ]:
        m = pat.search(text)
        if m:
            return m.group(1).split("\n")[0].strip()[:120]

    # Fallback: first non-empty line that isn't a header
    for line in text.splitlines():
        line = line.strip()
        if len(line) > 4 and not line.lower().startswith(("hi", "dear", "thanks", "regards")):
            return line[:120]
    return "unknown item"


def _extract_vendor(text: str, fallback: str) -> str:
    # Explicit "Vendor: X"
    m = re.search(r"(?:vendor|supplier)\s*[:\-]\s*(.+)", text, re.I)
    if m:
        return m.group(1).split("\n")[0].strip()[:80]

    # Signature-ish last non-empty lines
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    for ln in reversed(lines[-6:]):
        if any(k in ln.lower() for k in ("pvt", "ltd", "industries", "supplies", "labs", "packaging")):
            return ln[:80]
    return fallback


def parse_quote_text(
    text: str,
    *,
    source_type: str = "document",
    default_vendor: str = "Unknown Vendor",
    brand_hint: str | None = None,
) -> list[VendorQuote]:
    """Extract one or more VendorQuote objects from free text."""
    resolved = resolve_ingredient(_guess_item_name(text))
    # Also scan full text for known ingredients if title didn't resolve
    if not resolved:
        for line in text.splitlines():
            resolved = resolve_ingredient(line)
            if resolved:
                break
    if not resolved:
        # Try whole-document containment against aliases via resolver on chunks
        for chunk in re.split(r"[\n,;|/]+", text):
            resolved = resolve_ingredient(chunk.strip())
            if resolved:
                break

    if not resolved:
        return []

    ingredient_key, display = resolved

    unit_price = None
    for pat in PRICE_PATTERNS:
        m = pat.search(text)
        if m:
            unit_price = _parse_number(m.group(1))
            break
    if unit_price is None:
        # Generic "price: 420"
        m = re.search(r"(?:price|rate)\s*[:\-]\s*(?:₹|rs\.?|inr)?\s*([0-9,]+(?:\.[0-9]+)?)", text, re.I)
        if m:
            unit_price = _parse_number(m.group(1))
    if unit_price is None:
        return []

    moq = 0.0
    m = MOQ_PATTERN.search(text)
    if m:
        moq = _parse_number(m.group(1))

    lead = 14
    m = LEAD_PATTERN.search(text)
    if m:
        lead = int(m.group(1))
        if m.group(2):
            lead = max(lead, int(m.group(2)))

    vendor_name = _extract_vendor(text, default_vendor)
    certs = sorted({c.upper().replace("  ", " ") for c in CERT_PATTERN.findall(text)})

    quote = VendorQuote(
        quote_id=f"Q-{uuid.uuid4().hex[:8].upper()}",
        vendor_name=vendor_name,
        vendor_id=_slug(vendor_name),
        ingredient_key=ingredient_key,
        display_name=display,
        unit_price_inr=unit_price,
        moq_kg=moq,
        lead_time_days=lead,
        source_type=source_type,
        raw_excerpt=text[:500],
        quoted_at=utcnow(),
        brand_hint=brand_hint,
        certifications=certs,
    )
    return [quote]


def ingest_files(paths: Iterable[Path]) -> list[VendorQuote]:
    quotes: list[VendorQuote] = []
    for path in paths:
        text = path.read_text(encoding="utf-8", errors="ignore")
        # Optional brand hint from filename: brand__vendor__item.txt
        brand_hint = None
        parts = path.stem.split("__")
        if len(parts) >= 2 and parts[0].startswith("brand_"):
            brand_hint = parts[0].replace("brand_", "")
            default_vendor = parts[1].replace("_", " ").title()
        else:
            default_vendor = path.stem.replace("_", " ").title()

        parsed = parse_quote_text(
            text,
            source_type=_detect_source(path),
            default_vendor=default_vendor,
            brand_hint=brand_hint,
        )
        quotes.extend(parsed)
    return quotes
