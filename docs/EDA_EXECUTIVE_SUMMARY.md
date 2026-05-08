# EDA — Executive Summary

Closing document for the EDA phase of the Customer Churn Analysis
project. Inputs: `ecommerce_churn_v2.csv` (5,630 customers, overall
churn rate **16.84%**). Output: ranked drivers + dashboard plan to
hand off to the Tableau phase.

---

## Top 3 churn drivers (ranked)

| Rank | Driver | Segment | Churn rate | Lift vs base | n | Share of base |
| ---: | --- | --- | ---: | ---: | ---: | ---: |
| 1 | **High-risk combo** (corrected) | Tenure ≤ 6 mo. & Complain=1 & SatisfactionScore ≥ 4 | **60.96%** | **3.62×** | 251 | 4.5% |
| 2 | **Complaint flag** | Complain = 1 | 31.67% | 2.90× | 1,604 | 28.5% |
| 3 | **New customer (onboarding)** | Tenure 0–3 mo. | 41.86% | 2.49× | 1,560 | 27.7% |

Why these three:

- **#1 (combo)** is the most concentrated, highest-lift segment in the
  whole dataset. Tiny in absolute terms (4.5% of base) but the right
  audience for proactive intervention.
- **#2 (complaints)** is the strongest *isolated* preditor and easy to
  operationalize: complaint resolution flow → retention pipeline.
- **#3 (Tenure 0–3)** captures the largest at-risk volume (27.7% of the
  base, 1,560 customers). Pairs with #2 to drive an onboarding-quality
  narrative.

Secondary insight (not a headline driver, but useful for segmentation):
**`PreferredPaymentMode`** — COD churn 24.90% (lift 1.48×) vs Credit
Card 14.21% (lift 0.84×). Useful as a slicer dimension in the
dashboard, not as a hero metric.

---

## Data quality caveats (4)

Full detail in `DATA_QUALITY_NOTES.md`. Headlines:

1. **Survivorship bias in Tenure 24+** — 0% churn in 504 customers,
   but their risk profile (complaints, dissatisfaction) is identical
   to the rest of the base. Excluded from headline driver narrative;
   shown in supporting charts with a footnote.
2. **`SatisfactionScore` encoded inversely to its name** — empirical
   correlation with churn is positive (+0.10). High score = high
   dissatisfaction. All analysis after H3 uses this corrected
   direction; original H3 hypothesis was reformulated.
3. **Duplicate labels in `PreferredPaymentMode`** — `COD`/`Cash on
   Delivery` and `Credit Card`/`CC` were the same concept under two
   labels. Consolidated at the source in `clean_churn_v2.py`.
4. **Reverse causality on `CashbackAmount`** — significant correlation
   with retention but cashback window (last month) makes it an effect
   of engagement, not a lever. Not used as a driver.

---

## Dashboard plan (Tableau, Task 3)

### Narrative arc
**Who churns, why, and what to do about it.** The dashboard reads
top-to-bottom as a story, not as a wall of charts.

### Layout (3 sections)

#### Section 1 — "The Headline" (top of dashboard)
- **KPI card 1**: Overall churn rate (`16.84%`) + churner count (`948`)
- **KPI card 2**: High-risk combo size (`251` customers, `4.5%` of base)
- **KPI card 3**: High-risk combo churn rate (`60.96%`, lift `3.62×`)
- One sentence headline: *"4.5% of customers explain a disproportionate
  share of cancellations — and they are identifiable today."*

#### Section 2 — "The 3 drivers"
Three charts, equal weight, side by side:

- **Chart A — Tenure curve**: bar chart of churn rate by tenure bucket
  (0–3, 3–6, 6–12, 12–24). Tenure 24+ shown in muted color with footnote
  "*data caveat — see notes*". Highlights the 41.86% in 0–3.
- **Chart B — Complaint impact**: paired bars, Complain=0 vs Complain=1.
  Shows lift (2.90×) prominently.
- **Chart C — Risk cascade**: horizontal bar chart, lift cascade
  going Baseline → +Tenure≤6 → +Complain=1 → +Sat≥4 (the combo).
  Lets the reader see the additivity: each filter adds risk on top
  of the previous one.

#### Section 3 — "Segmentation explorer" (interactive)
- Single chart: churn rate by category, with a dimension switcher
  (`Gender`, `MaritalStatus`, `CityTier`, `PreferredPaymentMode`,
  `PreferedOrderCat`).
- This is where the COD vs Credit Card finding lives — as one of the
  options the user can pick from.
- Acts as a "go explore" affordance for stakeholders without
  cluttering the headline.

### Filters (global)
- `CityTier` (1 / 2 / 3)
- `Gender` (M / F)
- `MaritalStatus` (Single / Married / Divorced)

These three are clean categorical, balanced enough to make filtering
useful, and cover the typical recruiter "what about segment X?" question.

### Footer
- Link to GitHub repo
- One-line caveat: "*Dataset has 4 documented data-quality caveats —
  see project README.*"

### What is intentionally **not** in the dashboard
- `CashbackAmount` (reverse causality risk — see caveat 4)
- `Tenure 24+` segment (survivorship bias — see caveat 1)
- ML predictions (out of scope — analyst track, not data science)
- Feature engineering beyond the original columns

---

## Recommendations (one-liner each, for the README)

1. **Triage the high-risk combo (251 customers).** Save List for CS
   team. Lowest-cost, highest-yield retention action available in the
   data.
2. **Treat complaints as a churn warning, not a customer-service
   metric.** A complaint within the last month nearly triples churn
   probability.
3. **Invest in the first 3 months.** 41.86% of new customers churn in
   their onboarding window. This is where the volume problem lives.

---

## Files produced (EDA phase)

Code:
- `clean_churn_v2.py`              — cleaning pipeline (with payment consolidation)
- `eda_h1_tenure.py`                — H1
- `eda_h2_complain.py`              — H2
- `eda_h3_toxic_combo.py`           — H3 (original)
- `eda_h3b_toxic_combo_corrected.py`— H3 (corrected after caveat #2)
- `eda_h4_payment.py`               — H4
- `eda_h5_cashback.py`              — H5

Charts (`outputs/eda/`):
- `h1_churn_by_tenure.png`
- `h2_churn_by_complain.png`
- `h3_toxic_combo.png`
- `h3b_toxic_combo_corrected.png`
- `h4_churn_by_payment.png`
- `h5_cashback_distribution.png`

Documentation:
- `DATA_QUALITY_NOTES.md`           — 4 caveats with evidence + treatment
- `EDA_EXECUTIVE_SUMMARY.md`        — this file

Data:
- `ecommerce_churn_v2.csv`          — cleaned, consolidated, Tableau-ready
