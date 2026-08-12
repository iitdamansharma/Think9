"""Bundle Agent — find cross-brand volume aggregation opportunities."""

from __future__ import annotations

import uuid
from collections import defaultdict
from typing import Iterable

from nexus.models import (
    BundleOpportunity,
    Brand,
    DecisionStatus,
    IngredientNeed,
    VendorQuote,
)


def _best_quote_for_qty(quotes: list[VendorQuote], qty: float) -> VendorQuote | None:
    eligible = [q for q in quotes if q.moq_kg <= qty or q.moq_kg == 0]
    pool = eligible or quotes
    if not pool:
        return None
    # Prefer lower unit price, then faster lead time
    return sorted(pool, key=lambda q: (q.unit_price_inr, q.lead_time_days))[0]


def find_bundle_opportunities(
    needs: list[IngredientNeed],
    quotes: list[VendorQuote],
    brands: dict[str, Brand],
    *,
    min_brands: int = 2,
    min_savings_pct: float = 4.0,
) -> list[BundleOpportunity]:
    """Compare siloed buying vs portfolio-bundled buying per ingredient."""
    needs_by_ing: dict[str, list[IngredientNeed]] = defaultdict(list)
    for n in needs:
        needs_by_ing[n.ingredient_key].append(n)

    quotes_by_ing: dict[str, list[VendorQuote]] = defaultdict(list)
    for q in quotes:
        quotes_by_ing[q.ingredient_key].append(q)

    opportunities: list[BundleOpportunity] = []

    for ingredient_key, brand_needs in needs_by_ing.items():
        if len({n.brand_id for n in brand_needs}) < min_brands:
            continue
        qpool = quotes_by_ing.get(ingredient_key, [])
        if not qpool:
            continue

        combined_qty = sum(n.qty_kg for n in brand_needs)
        brand_ids = sorted({n.brand_id for n in brand_needs})
        brand_names = [brands[b].name for b in brand_ids if b in brands]
        display = brand_needs[0].display_name

        # Siloed cost: each brand picks best quote that meets its own MOQ
        siloed_cost = 0.0
        siloed_ok = True
        for n in brand_needs:
            bq = _best_quote_for_qty(qpool, n.qty_kg)
            if not bq:
                siloed_ok = False
                break
            siloed_cost += bq.unit_price_inr * n.qty_kg
        if not siloed_ok or combined_qty <= 0:
            continue

        bundled_quote = _best_quote_for_qty(qpool, combined_qty)
        if not bundled_quote:
            continue

        # Volume discount heuristic: if MOQ unlocks a lower quote, use it;
        # else apply a mild portfolio negotiation uplift (3–8%) modeled as
        # selecting the cheapest quote that becomes reachable at combined MOQ.
        bundled_unit = bundled_quote.unit_price_inr
        # Extra negotiation leverage when volume jumps 2x+ vs average brand buy
        avg_brand_qty = combined_qty / max(len(brand_ids), 1)
        if combined_qty >= 2.0 * avg_brand_qty and len(brand_ids) >= 3:
            bundled_unit *= 0.95  # 5% portfolio negotiation discount assumption

        bundled_cost = bundled_unit * combined_qty
        savings = siloed_cost - bundled_cost
        savings_pct = (savings / siloed_cost) * 100 if siloed_cost else 0.0
        if savings_pct < min_savings_pct:
            continue

        current_blended = siloed_cost / combined_qty
        rationale = (
            f"{len(brand_ids)} brands need {display}. "
            f"Siloed buy @ ~INR {current_blended:.1f}/unit vs bundled "
            f"@ INR {bundled_unit:.1f}/unit via {bundled_quote.vendor_name} "
            f"(MOQ {bundled_quote.moq_kg:g}, lead {bundled_quote.lead_time_days}d)."
        )

        opportunities.append(
            BundleOpportunity(
                opportunity_id=f"OPP-{uuid.uuid4().hex[:8].upper()}",
                ingredient_key=ingredient_key,
                display_name=display,
                brand_ids=brand_ids,
                brand_names=brand_names,
                combined_qty_kg=combined_qty,
                best_vendor_id=bundled_quote.vendor_id,
                best_vendor_name=bundled_quote.vendor_name,
                current_blended_unit_price=round(current_blended, 2),
                bundled_unit_price=round(bundled_unit, 2),
                estimated_monthly_savings_inr=round(savings, 0),
                savings_pct=round(savings_pct, 1),
                moq_kg=bundled_quote.moq_kg,
                lead_time_days=bundled_quote.lead_time_days,
                rationale=rationale,
                status=DecisionStatus.PENDING_REVIEW,
            )
        )

    opportunities.sort(key=lambda o: o.estimated_monthly_savings_inr, reverse=True)
    return opportunities


def summarize_savings(opps: Iterable[BundleOpportunity]) -> float:
    return float(sum(o.estimated_monthly_savings_inr for o in opps))
