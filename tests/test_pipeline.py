"""Lightweight tests for NEXUS PoC."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from nexus.agents.ingest_agent import parse_quote_text
from nexus.normalize import resolve_ingredient
from nexus.orchestrator import run_pipeline


def test_resolve_aliases():
    assert resolve_ingredient("Vitamin B3")[0] == "niacinamide"
    assert resolve_ingredient("VCO")[0] == "coconut_oil"
    assert resolve_ingredient("50ml amber jar")[0] == "glass_jar_50ml"


def test_parse_email_quote():
    text = """
    Vendor: ChemPure Labs
    Item: Niacinamide 99%
    Price: ₹1850/kg
    MOQ: 50 kg
    Lead time: 12 days
    """
    quotes = parse_quote_text(text, source_type="email")
    assert len(quotes) == 1
    assert quotes[0].ingredient_key == "niacinamide"
    assert quotes[0].unit_price_inr == 1850
    assert quotes[0].moq_kg == 50
    assert quotes[0].lead_time_days == 12


def test_pipeline_finds_opportunities_and_risks():
    result = run_pipeline()
    assert result.quotes_ingested >= 10
    assert len(result.opportunities) >= 1
    assert result.total_estimated_monthly_savings_inr > 0
    assert any(r.ingredient_key == "zinc_oxide" for r in result.risks)
