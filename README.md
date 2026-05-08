# Customer Churn Analysis — E-commerce Platform

[![Customer Churn Drivers Dashboard](dashboard_preview.png)](https://public.tableau.com/views/Customer_Churn_Analysis_Matheus_Adami_Tartari/CustomerChurnDriversDashboard)

> **🔗 Live dashboard:** [View on Tableau Public](https://public.tableau.com/views/Customer_Churn_Analysis_Matheus_Adami_Tartari/CustomerChurnDriversDashboard)
>
> *Stack: Python (pandas) · Tableau · GitHub*

---

## Intro

I'm **Matheus Adami Tartari**, a Data Analyst focused on turning customer behavior data into clear, decision-oriented dashboards. This project investigates the main behavioral drivers behind churn in an e-commerce platform — and shows how a small high-risk segment explains a disproportionate share of cancellations.

---

## Key Insight

Churn isn't evenly distributed. A **high-risk segment of just 4.5% of customers churns at 60.96%** — more than **3.6× the 16.84% baseline**. The combination of short tenure (≤ 6 months), a recent complaint, and a dissatisfaction signal identifies these customers in advance, making low-cost targeted retention possible.

Complaints alone make a customer nearly **3× more likely to churn**; combined with other risk signals, the effect compounds dramatically. The headline metric tells you almost nothing — concentration tells you everything.

---

## Problem

E-commerce platforms lose ~15–25% of customers a year to churn — but
not all customers churn for the same reason, and not all churners are
worth the same effort to retain. Generic retention campaigns tend to
spread budget evenly across a base in which a small subset of customers
explains a disproportionate share of cancellations.

This project asks two questions of a real e-commerce dataset:

1. **Who churns?** — Are there identifiable customer segments where
   churn risk is many times higher than the baseline?
2. **Why?** — Which customer attributes (tenure, satisfaction,
   complaints, payment behaviour) are the strongest predictors of
   churn, individually and in combination?

The deliverable is a Tableau dashboard that a CRM or growth team could
read in 30 seconds to decide where to focus retention spend.

---

## Data

| | |
| --- | --- |
| Source | Kaggle — *E Commerce Customer Churn Analysis and Prediction* |
| Rows | 5,630 customers |
| Columns | 20 (1 target + 19 features) |
| Target | `Churn` (binary, 0/1) |
| Overall churn rate | **16.84%** (948 churners) |
| Time window | Behavioural features measured over the last month; `Churn` label window not specified by source |

The dataset comes with categorical attributes (gender, marital status,
payment mode, preferred login device, preferred order category, city
tier) and behavioural metrics (tenure, app usage hours, order count,
days since last order, cashback amount, complaint flag, satisfaction
score).

The raw file ships with quality issues that I detected during EDA and
documented openly — see *Data Quality Caveats* below.

---

## Methodology

Stack: **Python (pandas) + Tableau Desktop**, with all code in the repo
for reproducibility.

The work proceeded in three phases:

### 1. Cleaning (`clean_churn_v2.py`)

Imputation per-column on the eight numeric columns that contained
missing values. Decision rule:

- Right-skewed distribution → median (resists outliers)
- Symmetric distribution → mean (textbook choice)
- > 30% nulls → drop (no column triggered this)

Categorical hygiene: consolidated duplicate labels in
`PreferredPaymentMode` (`COD`/`Cash on Delivery` and `Credit Card`/`CC`)
at the source so every downstream analysis works against a single
canonical set of labels. See *Caveat 3* below.

Output: `ecommerce_churn_v2.csv`, fully numeric where expected,
zero nulls, Tableau-ready.

### 2. EDA — Hypothesis-driven

Five hypotheses were tested in order, with statistical evidence
(two-proportion z-tests, Welch's t-test) where appropriate. Each test
produced a chart and a numeric finding before moving on.

| Hypothesis | Result | Evidence |
| --- | --- | --- |
| **H1** — Tenure is the main driver | Confirmed (with caveat) | Churn rate 41.86% in 0–3 months bucket vs 16.84% baseline. Lift 2.49×. |
| **H2** — Complaints predict churn | Confirmed | Complain=1 → 31.67% churn vs 10.93% for Complain=0. Lift 2.90×. z = 18.77, p < 0.001. |
| **H3** — Toxic combo (tenure + complaints + dissatisfaction) | Confirmed after correction | Initial framing used wrong direction of `SatisfactionScore` (see *Caveat 2*). Corrected combo (Tenure ≤ 6 AND Complain=1 AND Sat ≥ 4) reaches **60.96%** churn rate at lift **3.62×** — strongest segment in the dataset. |
| **H4** — Payment mode predicts churn | Moderate support | COD 24.90% (lift 1.48×) vs Credit Card 14.21% (lift 0.84×). Useful as segmentation, not as headline driver. |
| **H5** — Cashback retains customers | **Rejected on causal grounds** | Statistically significant correlation (Welch t = 13.98, Cohen's d = 0.42), but window of measurement makes cashback an effect of engagement rather than a lever of retention. See *Caveat 4*. |

### 3. Dashboard — Tableau

Two-tab Tableau workbook:

- **Churn Drivers Dashboard** — narrative top-down: KPIs → Risk
  Cascade (the combo) → individual drivers → segmentation explorer
  with parameter switcher.
- **Data Quality Notes** — dedicated tab surfacing the four caveats
  with their evidence, so reviewers see them as part of the work,
  not as a hidden footnote.

---

## Findings

### Top 3 churn drivers

| Rank | Driver | Segment | Churn rate | Lift | Customers | Share of base |
| ---: | --- | --- | ---: | ---: | ---: | ---: |
| 1 | **High-risk combo** | Tenure ≤ 6 mo. AND Complain=1 AND Sat ≥ 4 | 60.96% | 3.62× | 251 | 4.5% |
| 2 | **Complaint flag** | Complain = 1 | 31.67% | 2.90× | 1,604 | 28.5% |
| 3 | **New customer (onboarding)** | Tenure 0–3 months | 41.86% | 2.49× | 1,560 | 27.7% |

**Reading the table.** The high-risk combo is the most concentrated
opportunity in the dataset — only 4.5% of customers, but they cancel
at over 3.6× the baseline rate. It is also the most actionable: every
customer in this segment is identifiable from data already collected
(tenure, complaint history, satisfaction score). The complaint flag and
the early-tenure window are looser but address far larger volumes of
the base.

### Secondary insight (not in headline)

Payment mode is a useful customer-profile proxy, not a causal driver:

| Payment | Customers | Churn rate | Lift |
| --- | ---: | ---: | ---: |
| COD          |   514 | 24.90% | 1.48× |
| E wallet     |   614 | 22.80% | 1.35× |
| UPI          |   414 | 17.39% | 1.03× |
| Debit Card   | 2,314 | 15.38% | 0.91× |
| Credit Card  | 1,774 | 14.21% | 0.84× |

Customers who pay on delivery (lowest commitment to the platform)
churn at almost twice the rate of customers with a saved credit card.
The pattern is consistent with payment-mode as a proxy for lock-in: a
saved card is friction against switching, while COD has none.

---

## Data Quality Caveats

Four issues surfaced during EDA. I document them on the dashboard's
*Data Quality Notes* tab and (in full) in
[`DATA_QUALITY_NOTES.md`](./DATA_QUALITY_NOTES.md). Summary:

1. **Survivorship bias in the `Tenure 24+` bucket.** 504 customers,
   0% churn rate — but their risk-signal profile (complaints,
   dissatisfaction) is identical to the rest of the base. Most likely
   a left-truncation artefact in how the dataset was assembled. The
   24+ bucket is excluded from the headline driver narrative and shown
   in supporting charts with a footnote.

2. **`SatisfactionScore` is encoded inversely to its name.** Higher
   score correlates with **higher** churn (Pearson +0.10, monotonic
   from score 1 → score 5). All analysis after H3 treats `Sat ≥ 4` as
   the "dissatisfied" filter. The original H3 hypothesis was reformulated
   on the strength of this finding.

3. **Duplicate category labels in `PreferredPaymentMode`.** The raw
   data shipped seven labels for what are five payment methods — `COD`
   and `Cash on Delivery` referred to the same mode under two names,
   as did `Credit Card` and `CC`. The two pairs have inconsistent churn
   rates within the pair, suggesting two intake systems writing the
   same column. Consolidated at the source in `clean_churn_v2.py`.

4. **Reverse causality risk on `CashbackAmount`.** Stayers receive
   more cashback than churners (Welch t = 13.98, p < 0.001), but
   `CashbackAmount` is measured over the last month — meaning a
   disengaging customer mechanically earns less cashback because they
   shop less. The correlation is real; the causal arrow runs from
   engagement to both variables, not from cashback to retention.
   I document this as a textbook reverse-causality case study and
   exclude `CashbackAmount` from the dashboard's driver narrative.

---

## Limitations

- **Single-snapshot dataset.** No time series, no longitudinal view of
  individual customers. Churn risk is modelled as a static cross-section.
- **No causal identification.** The analysis is descriptive — it
  identifies high-risk segments but does not separate cause from
  correlation. Interventions on these segments would require an
  experimental design (holdout / quasi-experiment) to estimate effect.
- **Source documentation gaps.** The dataset's `Churn` label has no
  documented observation window, and `SatisfactionScore` has no
  documented direction. Both are inferred from empirical inspection
  and disclosed openly.
- **No customer-revenue join.** `CashbackAmount` is the only proxy for
  monetary value. A real engagement would join customer-level revenue
  to compute true value-at-risk.

---

## Recommendations

1. **Build a high-risk scoring model for the 4.5% toxic-combo segment** (Tenure ≤ 6 months + recent complaint + dissatisfaction signal). They churn at 60.96% — the most concentrated retention opportunity in the dataset, identifiable from data already collected.
2. **Treat complaints as churn warnings, not service tickets.** A complaint within the last month nearly triples churn probability — implement a fast-resolution workflow with proactive retention follow-up within 48 hours of any complaint flag.
3. **Invest heavily in the first 3 months of the customer lifecycle.** 41.86% of new customers churn in this window, and they represent 27.7% of the entire base — volume × concentration = highest-impact lever.

---

## Stack

- **Python 3** with `pandas`, `matplotlib`, `seaborn` — cleaning + EDA
- **Tableau Desktop** — dashboard
- **GitHub** — version control + portfolio surface
- All hypothesis tests implemented manually (z-test for proportions,
  Welch's t-test) without `scipy`, both for transparency and to keep
  the project's dependency footprint minimal.

---

## Repository contents

```
.
├── README.md                              ← you are here
├── dashboard_preview.png                  ← Tableau dashboard preview
├── dashboard.html                         ← interactive HTML demo (open in any browser)
├── LICENSE                                ← MIT
├── requirements.txt                       ← Python dependencies
│
├── E_Commerce_Dataset.xlsx                ← raw source (Kaggle)
├── ecommerce_churn_v2.csv                 ← cleaned, Tableau-ready
│
├── clean_churn_v2.py                      ← cleaning pipeline
├── eda_h1_tenure.py                       ← H1 — tenure
├── eda_h2_complain.py                     ← H2 — complaints
├── eda_h3_toxic_combo.py                  ← H3 — original toxic combo
├── eda_h3b_toxic_combo_corrected.py       ← H3 — corrected after data-quality caveat #2
├── eda_h4_payment.py                      ← H4 — payment mode
├── eda_h5_cashback.py                     ← H5 — cashback (reverse causality)
├── generate_html_dashboard.py             ← builds dashboard.html from the cleaned CSV
│
├── charts/                                ← static chart exports (PNG)
│   ├── h1_churn_by_tenure.png
│   ├── h2_churn_by_complain.png
│   ├── h3_toxic_combo.png
│   ├── h3b_toxic_combo_corrected.png
│   ├── h4_churn_by_payment.png
│   └── h5_cashback_distribution.png
│
└── docs/
    ├── EDA_EXECUTIVE_SUMMARY.md           ← top-3 drivers ranking + dashboard plan
    └── DATA_QUALITY_NOTES.md              ← 4 caveats with full evidence
```

---

## Reproducing the analysis

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Clean the raw Excel into the canonical CSV
python3 clean_churn_v2.py

# 3. Re-run any of the EDA hypotheses
python3 eda_h1_tenure.py
python3 eda_h2_complain.py
python3 eda_h3b_toxic_combo_corrected.py
python3 eda_h4_payment.py
python3 eda_h5_cashback.py

# 4. Regenerate the interactive HTML dashboard
python3 generate_html_dashboard.py
```

---

## Lessons Learned

This project reinforced the importance of combining data storytelling with analytical rigor. Three discoveries shaped the work as much as the conclusions did:

- A column **encoded inversely to its name** (`SatisfactionScore` — high score actually meant high *dissatisfaction*).
- A **survivorship bias** hidden in the long-tenure cohort (zero churners in 504 customers, but the same risk profile as the rest of the base).
- A **reverse-causality risk** in `CashbackAmount` that would have led to a wrong recommendation ("increase cashback to retain customers") if taken at face value.

Documenting these openly was the work itself, not a footnote — analytical maturity is in the questions you ask of the data, not just the answers you extract from it.

---

## License & data

The dataset is from Kaggle and subject to the original publisher's
license. The analysis code and dashboard in this repository are MIT
licensed unless otherwise noted.
