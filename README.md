# NEXUS — Cross-Portfolio Sourcing Intelligence for Think9

**Think9 AI & Intelligence Challenge submission**  
Track: *Cross-Portfolio Supply Chain & Sourcing Agent* (extended)

> One central agentic layer that turns messy vendor emails, chats, and PDFs into
> portfolio-wide buying decisions — unlocking volume bundles and surfacing supply risk
> across 30+ consumer brands.

---

## The Problem & Opportunity

Think9 builds **30+ brands in parallel**. Procurement today is still mostly **brand-siloed**:

| Bottleneck | Cost of status quo |
|---|---|
| Each brand negotiates alone | Missed MOQ tiers & volume discounts |
| Quotes live in email / WhatsApp / PDFs | No shared price memory |
| Ingredient aliases differ by team | “VCO” ≠ “Virgin Coconut Oil” in spreadsheets |
| Risk is invisible at portfolio level | Single-vendor shocks hit multiple launches |

**Why AI / agents (not another dashboard):** the input is unstructured, the matching problem is combinatorial, and the value only appears when you reason *across* brands in near-real time. A static BI report cannot open a vendor thread, normalize aliases, or propose a bundle with a human approval gate.

**Opportunity sizing (illustrative PoC on 8 brands):** the included sample run typically surfaces **₹50k–₹2L+/month** in identifiable bundle savings on a thin catalog — before packaging freight, payment-term leverage, or dual-sourcing gains. At 30+ brands and full ingredient+packaging spend, central sourcing intelligence becomes a core compounding advantage.

---

## System Architecture & Workflow

```
┌──────────────────────────────────────────────────────────────────────┐
│                        THINK9 BRAND PORTFOLIO                        │
│   Aura · Root · Petal · Zenith · Loom · Mira · Volt · Sage · …      │
└───────────────┬───────────────────────────────┬──────────────────────┘
                │ demand (ERP/Sheets)           │ vendor inbox
                ▼                               ▼
        ┌───────────────┐              ┌─────────────────┐
        │ Demand Normalizer│            │ Ingest Agent     │
        │ canonical SKUs   │            │ email/chat/PDF   │
        └────────┬────────┘              └────────┬────────┘
                 │                                │
                 └────────────┬───────────────────┘
                              ▼
                    ┌──────────────────┐
                    │  NEXUS Core      │
                    │  Bundle Agent    │
                    │  Risk Agent      │
                    │  Memory / audit  │
                    └────────┬─────────┘
                              ▼
                    ┌──────────────────┐
                    │ HITL Checkpoint  │
                    │ Approve / Reject │
                    │ / Renegotiate    │
                    └────────┬─────────┘
                              ▼
                    PO draft · Slack alert · weekly digest
```

### Agents

1. **Ingest Agent** — Regex + structure extraction from unstructured quote text (emails, WhatsApp exports, PDF text dumps). Production path swaps in LLM extraction with schema validation.
2. **Normalize Agent** — Maps free-text materials to a **canonical ingredient ontology** shared by all brands.
3. **Bundle Agent** — Simulates siloed vs portfolio purchase; ranks opportunities by ₹ savings and % lift.
4. **Risk Agent** — Flags no-quote SKUs, single-vendor concentration, MOQ traps, lead-time spikes, price dispersion.
5. **HITL Gate** — Opportunities remain `pending_review`. Capital moves only after procurement approval.

### Human-in-the-loop checkpoints

- Approve / reject / renegotiate each bundle.
- Risk alerts require acknowledged owners (brand ops or central procurement).
- No autonomous PO issuance in MVP (draft only).

---

## Proof of Concept (this repo)

Working Python prototype with:

- Sample **8 Think9-style brands** and shared demand file
- Unstructured **vendor inbox** (email / chat / PDF text)
- Seed structured quotes for volume tiers
- Multi-agent pipeline + CLI + Streamlit UI

### Quick start

```bash
cd think9-nexus
python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS/Linux
# source .venv/bin/activate

pip install -r requirements.txt

# CLI run
python demo.py

# Interactive dashboard
streamlit run app.py
```

### What you should see

- Quotes ingested from messy inbox files
- Ranked **bundle opportunities** with ₹/mo savings
- **Supply risks** (e.g. single-vendor zinc oxide)
- HITL approve/reject buttons in the UI

---

## Implementation Plan (30 days at Think9)

| Week | Outcome |
|---|---|
| **Days 1–7** | Connect 3 pilot brands’ demand sheets + Gmail vendor label. Ship ontology v0 (top 50 SKUs). Shadow mode: agents propose, humans ignore. |
| **Days 8–14** | LLM quote extraction with Pydantic validation. Slack “NEXUS digest” each morning. Measure: time-to-first-bundle proposal. |
| **Days 15–21** | HITL approval → PO draft in existing procurement tool. Vendor scorecards (OTIF, price drift). Dual-source recommendations. |
| **Days 22–30** | Expand to 10 brands. Weekly savings report to leadership. Fine-tune extraction on Think9 historical quotes. Go / no-go for full portfolio. |

### Suggested stack

| Layer | MVP | Scale |
|---|---|---|
| Orchestration | Python + this pipeline | Temporal / Prefect |
| Extraction | Rules → GPT-4.1 / Claude with JSON schema | Fine-tuned extractor |
| Memory | Postgres + pgvector | Same + vendor graph |
| UI | Streamlit / Slack | Internal Next.js ops console |
| Identity | Google Workspace | SSO + audit log |

---

## Repository map

```
think9-nexus/
  app.py                 # Streamlit demo
  demo.py                # CLI demo
  requirements.txt
  data/
    brands.json
    demand.json
    seed_quotes.json
    vendor_inbox/        # Unstructured quotes
  nexus/
    models.py
    normalize.py
    orchestrator.py
    agents/
      ingest_agent.py
      bundle_agent.py
      risk_agent.py
  docs/
    ARCHITECTURE.md
    ROADMAP_30_DAY.md
    SUBMISSION_EMAIL.md
```

---

## Why this wins for Think9

1. **Central by design** — one ontology, one risk view, many brands.
2. **Agentic where it matters** — unstructured intake + cross-brand reasoning + HITL.
3. **Measurable** — ₹ savings and risk counts from day one.
4. **Deployable in 30 days** — starts in shadow mode on three brands, no rip-and-replace ERP.

---

*Built for the Think9 AI & Intelligence Challenge · August 2026*
