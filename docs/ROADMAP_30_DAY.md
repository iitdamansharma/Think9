# 30-Day MVP Roadmap — NEXUS at Think9

## Goal

Ship a **shadow-mode** cross-portfolio sourcing agent on **3 pilot brands**, producing daily bundle/risk digests with human approval — measurable ₹ savings identified (not necessarily booked) by day 30.

## Team (suggested)

- 1 AI/automation engineer
- 1 procurement lead (part-time)
- 1 brand ops counterpart per pilot brand
- Sponsor: Head of Central Ops / Supply

## Week 1 — Foundations (Days 1–7)

**Outcomes**

- [ ] Pilot brands selected (shared ingredient overlap preferred)
- [ ] Ontology v0: top 50 materials + packaging SKUs
- [ ] Demand sheet template live; daily export working
- [ ] Gmail “vendor-quote” label + inbox watcher (or Zapier → webhook)
- [ ] Deploy this PoC internally; baseline manual savings estimate

**Exit criteria:** Pipeline runs nightly on real demand + ≥10 real quotes.

## Week 2 — Intelligence (Days 8–14)

**Outcomes**

- [ ] LLM extraction behind schema validator (fallback to rules)
- [ ] Slack/Teams `#nexus-sourcing` morning digest
- [ ] Alias learning UI (confirm unknown SKU → write ontology)
- [ ] Savings & risk dashboard for pilot brands

**Exit criteria:** ≥5 HITL-reviewed opportunities; false-positive rate noted.

## Week 3 — Action (Days 15–21)

**Outcomes**

- [ ] Approve → PO draft (PDF/CSV) into existing procurement flow
- [ ] Vendor scorecard v0 (price index, lead time, OTIF stub)
- [ ] Dual-source recommendations on High/Critical risks
- [ ] Audit log of every agent suggestion + human decision

**Exit criteria:** First consolidated PO issued from a NEXUS recommendation.

## Week 4 — Scale & Prove (Days 22–30)

**Outcomes**

- [ ] Expand to 10 brands or full category (e.g. all skincare)
- [ ] Leadership one-pager: identified vs captured savings
- [ ] Fine-tune extractor on labeled Think9 quotes
- [ ] Go / no-go for portfolio rollout + Track-3 memory integration

**Exit criteria:** Documented playbook + 30-day ROI narrative for execs.

## KPIs

| KPI | Day 14 target | Day 30 target |
|---|---|---|
| Quotes auto-parsed / week | 30 | 100 |
| Bundle proposals reviewed | 5 | 20 |
| Identified monthly savings | ₹2L+ | ₹10L+ (portfolio) |
| Median hours quote → proposal | < 24h | < 4h |
| Critical risks with owner | 100% | 100% |

## Risks & mitigations

| Risk | Mitigation |
|---|---|
| Brand teams bypass central buy | Shadow savings report creates pull |
| Bad LLM extractions | Schema validation + human confirm on low confidence |
| Vendor pushback on consolidation | Keep brand relationships; centralize price only first |
| Data in WhatsApp | Forward-bot + retention policy |
