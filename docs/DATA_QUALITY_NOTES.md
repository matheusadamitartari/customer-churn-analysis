# Data Quality Caveats

Notes captured during EDA on `ecommerce_churn_v2.csv` (5,630 rows, derived
from the Kaggle "E Commerce Customer Churn" dataset). These findings should
be reflected in the project README so they are visible in the portfolio.

---

## 1. Survivorship bias in the `Tenure 24+` segment (found in H1)

### What we observed
When churn rate is bucketed by tenure:

| Tenure bucket | Customers | Churn rate |
| --- | ---: | ---: |
| 0–3 months   | 1,560 | 41.86% |
| 3–6 months   | 590   |  7.46% |
| 6–12 months  | 1,584 |  9.85% |
| 12–24 months | 1,467 |  6.48% |
| **24+ months** | **504** | **0.00%** |

Zero churners in 504 customers is statistically implausible if the segment
were drawn from the same population as the rest.

### Why this is not a "loyalty" effect
Profile of risk signals in the 24+ segment vs. the rest:

| Risk signal | Tenure 24+ | Tenure <24 |
| --- | ---: | ---: |
| `Complain = 1` rate         | 28.97% | 28.44% |
| `SatisfactionScore` ≤ 2     | 30.56% | 31.14% |
| Mean `SatisfactionScore`    | 3.08   | 3.07   |

The 24+ group has **the same distribution of complaints and dissatisfaction
as the rest of the base, yet zero of them are labeled as churners**. A real
loyalty effect would manifest as fewer complaints / higher satisfaction in
that group. It does not.

Sub-check: among 24+ customers with `Complain=1` OR `SatisfactionScore<=2`
(n = 262), churn is also 0%.

### Most likely explanation
**Left-truncation / survivorship bias in how the dataset was assembled.**
The Kaggle source description does not specify the observation window for
the `Churn` label. The most consistent explanation with the evidence is
that customers tenured 24+ months are a survivor cohort by construction —
they could not be labeled as churners within the snapshot window. This is
common in static churn snapshots without explicit time framing.

### How we handled it
- **Kept the segment in the dataset** for transparency.
- **Excluded Tenure 24+ from the headline driver narrative** because the
  evidence does not support a "loyalty" interpretation.
- **Disclosed this caveat** here and in the README.

---

## 2. `SatisfactionScore` is encoded inversely to its name (found in H3)

### What we observed
Initial hypothesis H3 used `SatisfactionScore <= 2` as a proxy for
"unhappy customer". Results were inconsistent: this filter *reduced* churn
rate in every combination it appeared in, instead of amplifying it.

A direct check of churn rate by score level:

| `SatisfactionScore` | Customers | Churn rate |
| ---: | ---: | ---: |
| 1 | 1,164 | 11.51% |
| 2 |   586 | 12.63% |
| 3 | 1,698 | 17.20% |
| 4 | 1,074 | 17.13% |
| 5 | 1,108 | 23.83% |

`Pearson(SatisfactionScore, Churn) = +0.1055` — positive and monotonic.

### Interpretation
**Higher score = more dissatisfied** in this dataset. The variable behaves
as a "dissatisfaction intensity" or "complaint severity" measure, not as a
satisfaction measure. The data dictionary describes the column only as
"Satisfactory score of customer on service", with no indication of scale
direction. The empirical evidence is unambiguous.

### How we handled it
We re-ran H3 with both encodings to make the difference explicit.

| Toxic combo definition | n | Churn rate | Lift vs base |
| --- | ---: | ---: | ---: |
| Tenure ≤ 6 & Complain=1 (no Sat filter)               | 659 | 56.90% | 3.38× |
| Original: Tenure ≤ 6 & **Sat ≤ 2** & Complain=1       | 227 | 47.58% | 2.83× |
| Corrected: Tenure ≤ 6 & **Sat ≥ 4** & Complain=1      | 251 | **60.96%** | **3.62×** |

The corrected combo is the strongest segment found anywhere in the
analysis. Adding `Sat ≥ 4` to the Tenure-and-Complain filter raises churn
from 56.90% to 60.96%, confirming that the `SatisfactionScore` signal is
real and additive once the direction is right.

For the rest of the analysis and the dashboard we treat **high score as
high dissatisfaction**.

---

## 3. Duplicate category labels in `PreferredPaymentMode` (found in H4)

### What we observed
The raw column had **7 distinct labels**, but two pairs clearly described
the same payment method under different names:

| Pair | Labels | Customers | Churn rate |
| --- | --- | ---: | ---: |
| Cash on delivery | `COD`             | 365 | 28.77% |
|                  | `Cash on Delivery`| 149 | 15.44% |
| Credit card      | `Credit Card`     | 1,501 | 12.86% |
|                  | `CC`              | 273 |   21.61% |

If these labels referred to the same concept and the records were drawn
from the same population, the churn rates within each pair should match
within sampling noise. They don't: **13.3 pp apart for COD vs. Cash on
Delivery, 8.7 pp apart for Credit Card vs. CC** — far too large for
chance at these sample sizes.

### Most likely explanation
**Inconsistent label hygiene at intake.** The dataset description does
not flag a schema change, but the pattern (one short code + one long
form per concept) is typical of two different intake systems or app
versions writing to the same column without normalization.

### How we handled it
Consolidated at the source in `clean_churn_v2.py` (Step 7b) with a
canonical mapping:

```
Cash on Delivery -> COD
CC               -> Credit Card
```

After consolidation, `PreferredPaymentMode` has 5 canonical labels
(Debit Card, Credit Card, E wallet, COD, UPI). All downstream EDA and
the Tableau dashboard read the consolidated CSV — a **single source of
truth**. The discrepancy in churn rates between the two former labels
within each pair is preserved in the consolidated number; we make no
claim about which pre-consolidation label was "correct" because we have
no way to distinguish them.

---

## 4. Reverse causality risk on `CashbackAmount` (found in H5)

### What we observed
Hypothesis H5 asked whether cashback retains customers. Comparing the
`CashbackAmount` distribution between churners and non-churners:

| Group | n | Mean | Median | Std |
| --- | ---: | ---: | ---: | ---: |
| Stayers (Churn=0)  | 4,682 | 180.64 | 166.12 | 50.43 |
| Churners (Churn=1) |   948 | 160.37 | 149.66 | 38.44 |

- Mean difference: +20.26 (stayers receive more cashback)
- Welch's t-test: t = 13.98, p < 0.001 (highly significant)
- Cohen's d = 0.417 (small-to-medium effect)

### Why we do not call cashback a retention driver
The data dictionary defines `CashbackAmount` as **"Average cashback in
last month"**. That window is the analytical trap:

- Cashback is awarded *as a function of orders*. A customer who is
  already disengaging shops less in the last month, and therefore earns
  less cashback.
- The same customer is also more likely to be labeled `Churn=1`.

In other words, **low cashback and churn share a common upstream cause
(declining engagement)**. The correlation is real, but the direction of
the arrow runs from engagement to both variables — not from cashback to
retention.

With n = 5,630, a small effect (d = 0.417) is enough to cross any
significance threshold. Statistical significance is not evidence of
causal direction here.

### How we handled it
- **Not used as a driver in the dashboard.** Recommending "increase
  cashback to reduce churn" on the basis of this evidence would burn
  marketing budget on a lever the data does not support.
- **Documented as a textbook reverse-causality case study** for the
  portfolio README — the analytical takeaway is more interesting than
  the result itself.
- **Open question for future work**: a quasi-experimental design
  (varying cashback exogenously to a holdout) would be required to
  measure cashback's true effect on retention.

---

## How these caveats are surfaced in the project

- This file (`DATA_QUALITY_NOTES.md`) is the source of truth.
- The GitHub README links to this file under a "Data Quality Caveats"
  section.
- The Tableau dashboard includes a footnote referencing both caveats.
- Where a chart is sensitive to either caveat, an asterisk + footnote is
  shown directly on the chart.
