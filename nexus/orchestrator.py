"""Orchestrator — runs ingest → normalize → bundle → risk with HITL queue."""

from __future__ import annotations

import json
import uuid
from pathlib import Path

from nexus.agents.bundle_agent import find_bundle_opportunities, summarize_savings
from nexus.agents.ingest_agent import ingest_files
from nexus.agents.risk_agent import assess_risks
from nexus.models import Brand, IngredientNeed, PipelineResult, VendorQuote, utcnow
from nexus.normalize import display_name


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def load_brands(path: Path | None = None) -> dict[str, Brand]:
    p = path or DATA / "brands.json"
    raw = json.loads(p.read_text(encoding="utf-8"))
    return {b["id"]: Brand(**b) for b in raw}


def load_needs(path: Path | None = None) -> list[IngredientNeed]:
    p = path or DATA / "demand.json"
    raw = json.loads(p.read_text(encoding="utf-8"))
    needs: list[IngredientNeed] = []
    for row in raw:
        key = row["ingredient_key"]
        needs.append(
            IngredientNeed(
                brand_id=row["brand_id"],
                ingredient_key=key,
                display_name=row.get("display_name") or display_name(key),
                qty_kg=float(row["qty_kg"]),
            )
        )
    return needs


def load_seed_quotes(path: Path | None = None) -> list[VendorQuote]:
    """Optional structured quotes to complement unstructured file ingest."""
    p = path or DATA / "seed_quotes.json"
    if not p.exists():
        return []
    raw = json.loads(p.read_text(encoding="utf-8"))
    return [VendorQuote(**q) for q in raw]


def collect_unstructured_paths() -> list[Path]:
    folder = DATA / "vendor_inbox"
    if not folder.exists():
        return []
    return sorted(
        [
            p
            for p in folder.iterdir()
            if p.suffix.lower() in {".txt", ".md", ".email", ".chat"}
        ]
    )


def run_pipeline(
    *,
    include_seed_quotes: bool = True,
) -> PipelineResult:
    brands = load_brands()
    needs = load_needs()

    quotes = ingest_files(collect_unstructured_paths())
    if include_seed_quotes:
        quotes.extend(load_seed_quotes())

    # Deduplicate near-identical vendor+ingredient+price
    dedup: dict[tuple, VendorQuote] = {}
    for q in quotes:
        key = (q.vendor_id, q.ingredient_key, round(q.unit_price_inr, 2), q.moq_kg)
        dedup[key] = q
    quotes = list(dedup.values())

    opportunities = find_bundle_opportunities(needs, quotes, brands)
    risks = assess_risks(needs, quotes)
    total_savings = summarize_savings(opportunities)

    top = opportunities[0] if opportunities else None
    summary = (
        f"Ingested {len(quotes)} quotes across {len(brands)} brands. "
        f"Found {len(opportunities)} bundle opportunities "
        f"(~INR {total_savings:,.0f}/mo) and {len(risks)} supply risks. "
    )
    if top:
        summary += (
            f"Top opportunity: {top.display_name} across {len(top.brand_ids)} brands "
            f"saving ~INR {top.estimated_monthly_savings_inr:,.0f}/mo ({top.savings_pct}%)."
        )

    return PipelineResult(
        run_id=f"RUN-{uuid.uuid4().hex[:8].upper()}",
        ran_at=utcnow(),
        quotes_ingested=len(quotes),
        needs_matched=len(needs),
        opportunities=opportunities,
        risks=risks,
        total_estimated_monthly_savings_inr=total_savings,
        summary=summary,
    )


def result_to_dict(result: PipelineResult) -> dict:
    return json.loads(result.model_dump_json())
