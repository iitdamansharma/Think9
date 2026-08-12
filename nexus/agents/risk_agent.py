"""Risk Agent — flag supply concentration, MOQ traps, lead-time spikes."""

from __future__ import annotations

import uuid
from collections import defaultdict

from nexus.models import (
    DecisionStatus,
    IngredientNeed,
    RiskLevel,
    SupplyRisk,
    VendorQuote,
)


def assess_risks(
    needs: list[IngredientNeed],
    quotes: list[VendorQuote],
) -> list[SupplyRisk]:
    risks: list[SupplyRisk] = []

    needs_by_ing: dict[str, list[IngredientNeed]] = defaultdict(list)
    for n in needs:
        needs_by_ing[n.ingredient_key].append(n)

    quotes_by_ing: dict[str, list[VendorQuote]] = defaultdict(list)
    for q in quotes:
        quotes_by_ing[q.ingredient_key].append(q)

    for ingredient_key, brand_needs in needs_by_ing.items():
        qpool = quotes_by_ing.get(ingredient_key, [])
        brands = sorted({n.brand_id for n in brand_needs})
        total_qty = sum(n.qty_kg for n in brand_needs)
        display = brand_needs[0].display_name

        # 1) No quotes at all
        if not qpool:
            risks.append(
                SupplyRisk(
                    risk_id=f"RSK-{uuid.uuid4().hex[:8].upper()}",
                    level=RiskLevel.CRITICAL,
                    ingredient_key=ingredient_key,
                    title=f"No active quotes for {display}",
                    detail="Demand exists across brands but NEXUS found zero parseable vendor quotes.",
                    affected_brands=brands,
                    recommended_action="Trigger RFQ to at least 3 approved vendors within 48h.",
                    status=DecisionStatus.AUTO_FLAGGED,
                )
            )
            continue

        # 2) Single-vendor concentration
        vendors = {q.vendor_id for q in qpool}
        if len(vendors) == 1:
            risks.append(
                SupplyRisk(
                    risk_id=f"RSK-{uuid.uuid4().hex[:8].upper()}",
                    level=RiskLevel.HIGH,
                    ingredient_key=ingredient_key,
                    title=f"Single-vendor dependency: {display}",
                    detail=f"Only {next(iter(qpool)).vendor_name} is quoting this SKU across the portfolio.",
                    affected_brands=brands,
                    recommended_action="Onboard a backup vendor; cap single-vendor share at 60%.",
                    status=DecisionStatus.AUTO_FLAGGED,
                )
            )

        # 3) MOQ traps — brand cannot meet MOQ alone
        for n in brand_needs:
            blocking = [q for q in qpool if q.moq_kg > n.qty_kg]
            if blocking and all(q.moq_kg > n.qty_kg for q in qpool):
                risks.append(
                    SupplyRisk(
                        risk_id=f"RSK-{uuid.uuid4().hex[:8].upper()}",
                        level=RiskLevel.MEDIUM,
                        ingredient_key=ingredient_key,
                        title=f"MOQ trap for brand {n.brand_id} on {display}",
                        detail=(
                            f"Brand need {n.qty_kg:g}kg < lowest MOQ "
                            f"{min(q.moq_kg for q in qpool):g}. Siloed buy will fail or overstock."
                        ),
                        affected_brands=[n.brand_id],
                        recommended_action="Route through portfolio bundle or negotiate lower MOQ.",
                        status=DecisionStatus.AUTO_FLAGGED,
                    )
                )

        # 4) Lead-time outliers
        leads = [q.lead_time_days for q in qpool]
        if leads and max(leads) >= 30 and max(leads) >= 2 * min(leads):
            slow = max(qpool, key=lambda q: q.lead_time_days)
            risks.append(
                SupplyRisk(
                    risk_id=f"RSK-{uuid.uuid4().hex[:8].upper()}",
                    level=RiskLevel.MEDIUM,
                    ingredient_key=ingredient_key,
                    title=f"Lead-time spike: {display}",
                    detail=(
                        f"{slow.vendor_name} quotes {slow.lead_time_days}d vs best {min(leads)}d. "
                        f"Portfolio monthly demand ~{total_qty:g}."
                    ),
                    affected_brands=brands,
                    recommended_action="Prefer fast vendors for launch SKUs; dual-source for buffer.",
                    status=DecisionStatus.AUTO_FLAGGED,
                )
            )

        # 5) Price dispersion (possible bad deals)
        prices = [q.unit_price_inr for q in qpool]
        if len(prices) >= 2 and max(prices) > 1.35 * min(prices):
            risks.append(
                SupplyRisk(
                    risk_id=f"RSK-{uuid.uuid4().hex[:8].upper()}",
                    level=RiskLevel.LOW,
                    ingredient_key=ingredient_key,
                    title=f"Wide price dispersion on {display}",
                    detail=(
                        f"Quotes range INR {min(prices):.0f}-{max(prices):.0f}. "
                        "Some brands may be overpaying in siloed negotiations."
                    ),
                    affected_brands=brands,
                    recommended_action="Share best-price benchmark centrally; renegotiate outliers.",
                    status=DecisionStatus.AUTO_FLAGGED,
                )
            )

    # Severity sort
    order = {
        RiskLevel.CRITICAL: 0,
        RiskLevel.HIGH: 1,
        RiskLevel.MEDIUM: 2,
        RiskLevel.LOW: 3,
    }
    risks.sort(key=lambda r: order[r.level])
    return risks
