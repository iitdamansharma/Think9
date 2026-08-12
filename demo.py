#!/usr/bin/env python3
"""NEXUS CLI — run the cross-portfolio sourcing pipeline once."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Allow running without install: python demo.py
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from nexus.orchestrator import run_pipeline


def _ascii_inr(text: str) -> str:
    """Windows cp1252 consoles cannot print the rupee glyph."""
    return text.replace("₹", "INR ")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Think9 NEXUS sourcing pipeline")
    parser.add_argument("--json", type=Path, help="Write full result JSON to path")
    args = parser.parse_args()

    console = Console(legacy_windows=False, force_terminal=True)
    console.print(
        Panel.fit(
            "[bold]NEXUS[/bold] - Cross-Portfolio Sourcing Intelligence\n"
            "Think9 AI & Intelligence Challenge | PoC",
            border_style="cyan",
        )
    )

    result = run_pipeline()
    console.print(f"\n[green]{_ascii_inr(result.summary)}[/green]\n")

    opp_table = Table(title="Bundle Opportunities (Human Review Queue)", show_lines=True)
    opp_table.add_column("Ingredient")
    opp_table.add_column("Brands")
    opp_table.add_column("Qty", justify="right")
    opp_table.add_column("Vendor")
    opp_table.add_column("Save INR/mo", justify="right")
    opp_table.add_column("%", justify="right")

    for o in result.opportunities:
        opp_table.add_row(
            o.display_name,
            ", ".join(o.brand_names),
            f"{o.combined_qty_kg:g}",
            o.best_vendor_name,
            f"{o.estimated_monthly_savings_inr:,.0f}",
            f"{o.savings_pct:.1f}%",
        )
    console.print(opp_table)

    risk_table = Table(title="Supply Risks", show_lines=True)
    risk_table.add_column("Level")
    risk_table.add_column("Title")
    risk_table.add_column("Action")
    for r in result.risks:
        style = {
            "critical": "bold red",
            "high": "red",
            "medium": "yellow",
            "low": "dim",
        }.get(r.level.value, "")
        risk_table.add_row(
            f"[{style}]{r.level.value.upper()}[/{style}]",
            r.title,
            r.recommended_action,
        )
    console.print(risk_table)

    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(result.model_dump_json(indent=2), encoding="utf-8")
        console.print(f"\nWrote [cyan]{args.json}[/cyan]")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
