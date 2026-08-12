"""NEXUS Streamlit demo — Think9 Cross-Portfolio Sourcing Intelligence."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from nexus.orchestrator import load_brands, load_needs, run_pipeline

st.set_page_config(
    page_title="NEXUS · Think9",
    page_icon="⬡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Instrument+Serif:ital@0;1&display=swap');
      html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
      h1, h2, h3 { font-family: 'Instrument Serif', Georgia, serif !important; letter-spacing: -0.02em; }
      .block-container { padding-top: 1.5rem; }
      div[data-testid="stMetricValue"] { font-family: 'Instrument Serif', Georgia, serif; }
      .nx-badge {
        display: inline-block; padding: 0.15rem 0.55rem; border-radius: 4px;
        font-size: 0.75rem; font-weight: 600; letter-spacing: 0.04em; text-transform: uppercase;
      }
      .nx-pending { background: #FFF3D6; color: #8A5A00; }
      .nx-critical { background: #FDE8E8; color: #9B1C1C; }
      .nx-high { background: #FFEDD5; color: #9A3412; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def _run():
    return run_pipeline()


def main() -> None:
    st.title("NEXUS")
    st.caption(
        "Cross-portfolio sourcing intelligence for Think9’s 30+ brands — "
        "ingest unstructured vendor data · unlock volume bundles · flag supply risk."
    )

    with st.sidebar:
        st.header("Controls")
        if st.button("Re-run pipeline", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
        st.markdown("---")
        st.markdown("**PoC scope**")
        brands = load_brands()
        needs = load_needs()
        st.write(f"{len(brands)} sample brands")
        st.write(f"{len(needs)} demand lines")
        st.write("Email · chat · PDF text ingest")
        st.markdown("---")
        st.markdown(
            "Human-in-the-loop: bundle opportunities stay "
            "`pending_review` until procurement approves."
        )

    result = _run()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Quotes ingested", result.quotes_ingested)
    c2.metric("Bundle opportunities", len(result.opportunities))
    c3.metric("Supply risks", len(result.risks))
    c4.metric(
        "Est. monthly savings",
        f"INR {result.total_estimated_monthly_savings_inr:,.0f}",
    )

    st.info(result.summary)

    tab_opp, tab_risk, tab_flow, tab_arch = st.tabs(
        ["Opportunities", "Risks", "Agent workflow", "Architecture"]
    )

    with tab_opp:
        if not result.opportunities:
            st.warning("No opportunities above savings threshold.")
        else:
            rows = []
            for o in result.opportunities:
                rows.append(
                    {
                        "Ingredient": o.display_name,
                        "Brands": ", ".join(o.brand_names),
                        "Combined qty": o.combined_qty_kg,
                        "Vendor": o.best_vendor_name,
                        "Siloed ₹/unit": o.current_blended_unit_price,
                        "Bundled ₹/unit": o.bundled_unit_price,
                        "Savings ₹/mo": o.estimated_monthly_savings_inr,
                        "Savings %": o.savings_pct,
                        "Lead days": o.lead_time_days,
                        "Status": o.status.value,
                        "Rationale": o.rationale,
                    }
                )
            df = pd.DataFrame(rows)
            fig = px.bar(
                df,
                x="Ingredient",
                y="Savings ₹/mo",
                color="Savings %",
                title="Estimated monthly savings by bundling",
                color_continuous_scale="Teal",
            )
            fig.update_layout(margin=dict(l=10, r=10, t=40, b=10), height=360)
            st.plotly_chart(fig, use_container_width=True)

            st.dataframe(df.drop(columns=["Rationale"]), use_container_width=True, hide_index=True)

            st.subheader("Human review queue")
            for o in result.opportunities:
                with st.expander(
                    f"{o.display_name} · INR {o.estimated_monthly_savings_inr:,.0f}/mo · {o.status.value}"
                ):
                    st.write(o.rationale)
                    a1, a2, a3 = st.columns(3)
                    if a1.button("Approve bundle", key=f"ok_{o.opportunity_id}"):
                        st.success(
                            f"Marked approved (demo). Next step: auto-draft PO to {o.best_vendor_name}."
                        )
                    if a2.button("Reject", key=f"no_{o.opportunity_id}"):
                        st.warning("Rejected — remains siloed for this cycle.")
                    if a3.button("Request renegotiation", key=f"rn_{o.opportunity_id}"):
                        st.info("Negotiation agent would open a vendor thread (stub).")

    with tab_risk:
        if not result.risks:
            st.success("No material risks flagged.")
        else:
            for r in result.risks:
                color = {
                    "critical": "🔴",
                    "high": "🟠",
                    "medium": "🟡",
                    "low": "⚪",
                }[r.level.value]
                st.markdown(f"**{color} {r.level.value.upper()} — {r.title}**")
                st.caption(
                    f"Brands: {', '.join(r.affected_brands)} · Status: {r.status.value}"
                )
                st.write(r.detail)
                st.write(f"**Action:** {r.recommended_action}")
                st.divider()

    with tab_flow:
        st.markdown(
            """
### Agent loop (this PoC)

1. **Ingest Agent** — Parses emails, WhatsApp-style chats, and PDF text extracts from `data/vendor_inbox/`.
2. **Normalize Agent** — Maps messy SKU names (`VCO`, `Vitamin B3`, `50ml amber jar`) to a canonical portfolio ontology.
3. **Bundle Agent** — Compares siloed brand buys vs portfolio MOQ/volume tiers; ranks ₹ savings.
4. **Risk Agent** — Flags single-vendor concentration, MOQ traps, lead-time spikes, price dispersion.
5. **HITL Gate** — Opportunities stay `pending_review` until procurement approves.

No purchase order is issued without a human. Agents multiply speed; humans keep capital control.
            """
        )
        st.code(
            "vendor inbox → ingest → normalize → bundle + risk → HITL queue → (approve) → PO draft",
            language="text",
        )

    with tab_arch:
        st.markdown(
            """
### Central deployment across 30+ brands

| Layer | Role |
|---|---|
| Brand demand feeds | ERP / Google Sheets / Airtable per brand |
| Vendor inbox | Gmail · WhatsApp Business · PDF RFQs |
| NEXUS core | Multi-agent pipeline (this repo) |
| Memory | Quote history · decisions · vendor scorecards |
| Surfaces | Procurement Slack bot · dashboard · weekly digest |

**Why agentic (not a spreadsheet):** quotes arrive unstructured, aliases drift per brand,
MOQ math is combinatorial, and risk patterns only appear at portfolio scale.
            """
        )
        st.markdown(f"**Run ID:** `{result.run_id}` · {result.ran_at.isoformat()}Z")


if __name__ == "__main__":
    main()
