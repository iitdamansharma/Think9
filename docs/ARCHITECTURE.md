# NEXUS Architecture

## Design principles

1. **Portfolio-first** — optimize for Think9 central, not a single brand ERP screen.
2. **Unstructured-native** — assume quotes arrive as email/chat/PDF, not clean APIs.
3. **Agents propose, humans dispose** — especially for cash outflows.
4. **Ontology beats vibes** — every material resolves to a canonical key before math.
5. **Audit everything** — every suggestion cites source quotes and assumptions.

## Component detail

### 1. Demand intake

- Sources: Airtable / Sheets / ERP export per brand
- Fields: `brand_id`, `ingredient_key` (or raw name), `qty`, `needed_by`
- Cadence: daily sync; launch calendars can push urgency flags

### 2. Vendor inbox ingest

```
Gmail label "vendor-quote"
WhatsApp Business export / forward bot
PDF RFQ → text layer (OCR if needed)
```

Ingest Agent responsibilities:

- Detect vendor identity
- Extract price, MOQ, lead time, certs
- Attach `brand_hint` when thread is brand-specific
- Emit typed `VendorQuote` objects (fail closed if price missing)

### 3. Normalization

`nexus/normalize.py` maintains alias → canonical key maps.

Production evolution:

- Embedding nearest-neighbor for unknown aliases
- Human confirm → alias written back to ontology (learning loop)

### 4. Bundle reasoning

For each ingredient with ≥2 brands:

1. Compute siloed cost (best feasible quote per brand qty)
2. Compute bundled cost (best quote at combined qty + optional negotiation factor)
3. Emit opportunity if savings ≥ threshold (PoC default 4%)

### 5. Risk reasoning

Rules (extendable to ML anomaly scores):

| Signal | Severity |
|---|---|
| Zero quotes for demanded SKU | Critical |
| Single vendor only | High |
| Brand qty < all MOQs | Medium |
| Lead time ≥30d and ≥2× best | Medium |
| Max price > 1.35× min | Low |

### 6. HITL & action layer

States: `pending_review` → `approved` | `rejected` | renegotiate loop

Approved actions (MVP):

- Draft consolidated PO
- Notify brand ops owners
- Log decision into institutional memory (feeds Track 3 “Think9 Brain” later)

## Sequence (happy path)

```mermaid
sequenceDiagram
    participant B as Brand Ops
    participant V as Vendor
    participant I as Ingest Agent
    participant N as Normalize
    participant U as Bundle+Risk
    participant H as Human Procurement
    B->>I: demand sync
    V->>I: quote email/chat/PDF
    I->>N: raw quotes
    N->>U: canonical quotes + demand
    U->>H: opportunities + risks
    H->>V: approved PO / renegotiation
```

## Security & governance

- Vendor docs may contain pricing — encrypt at rest, RBAC by role
- PII minimization on WhatsApp exports
- Dual control for POs above threshold
- Full prompt/tool audit if LLM extraction enabled

## Extension paths

| Adjacent track | Hook |
|---|---|
| Consumer Intelligence | Ingredient trend spikes → preemptive RFQ |
| Think9 Brain | Decision memory of approved vendors & playbooks |
| Creative Engine | Packaging SKU changes sync to creative briefs |
| Feedback Hub | Quality complaints → auto risk on vendor score |
