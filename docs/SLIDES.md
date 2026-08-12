# NEXUS — Slide Deck Outline (copy into Google Slides / PPT)

Use ~8–10 slides. Keep each slide sparse.

---

## Slide 1 — Title
**NEXUS**  
Cross-Portfolio Sourcing Intelligence for Think9  
*Agents propose. Humans approve. Portfolio wins.*  
Think9 AI & Intelligence Challenge · Aug 2026

## Slide 2 — The Bottleneck
- 30+ brands buying in silos
- Quotes trapped in email / WhatsApp / PDFs
- Missed MOQ tiers & volume discounts
- Supply risk invisible until a launch slips

## Slide 3 — Why Agentic
| Spreadsheet / BI | NEXUS agents |
|---|---|
| Needs clean rows | Reads messy vendor text |
| Per-brand view | Cross-brand reasoning |
| Static report | Continuous proposals + HITL |

## Slide 4 — Solution in one line
Central ingest → canonical ontology → bundle + risk agents → human checkpoint → PO draft

## Slide 5 — Architecture
Show the diagram from `docs/ARCHITECTURE.md`  
Highlight: Brand demand + Vendor inbox → NEXUS core → HITL → Action

## Slide 6 — PoC Results (sample 8 brands)
- 20 quotes ingested
- **5 bundle opportunities**
- **~INR 2.0L / month** identified savings
- 14 supply risks (incl. single-vendor concentration)
- Top win: Kraft mailers across 3 brands (~24% save)

## Slide 7 — Human-in-the-loop
Opportunities stay `pending_review`  
Approve · Reject · Renegotiate  
No autonomous spend

## Slide 8 — 30-Day Plan
W1 Ontology + 3 pilot brands (shadow)  
W2 LLM extract + Slack digest  
W3 Approve → PO draft  
W4 10 brands + ROI one-pager

## Slide 9 — Ask
Pilot NEXUS on one category (actives + packaging) for 30 days  
Success = first consolidated PO + tracked identified savings

## Slide 10 — Demo
`python demo.py`  
`streamlit run app.py`  
Repo: think9-nexus
