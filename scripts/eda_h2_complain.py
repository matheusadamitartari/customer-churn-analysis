"""
H2 - Does raising a complaint predict churn?

Compares churn rate between Complain=0 and Complain=1.
Lift = ratio of the two rates.
Significance: two-proportion z-test (manual, no scipy).
"""
import math
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
CSV_PATH    = PROJECT_DIR / "ecommerce_churn_v2.csv"
OUT_DIR     = PROJECT_DIR / "outputs" / "eda"
OUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(CSV_PATH)

# ---------------------------------------------------------------------------
# 2x2 contingency: Complain x Churn
# ---------------------------------------------------------------------------
agg = (df.groupby("Complain")
         .agg(customers=("Churn","size"),
              churners =("Churn","sum"),
              churn_rate=("Churn","mean"))
         .reset_index())
agg["churn_rate_pct"] = (agg["churn_rate"] * 100).round(2)

print("=" * 70)
print("H2 - Churn rate by Complain flag")
print("=" * 70)
print(agg[["Complain","customers","churners","churn_rate_pct"]].to_string(index=False))

p0 = float(agg.loc[agg["Complain"] == 0, "churn_rate"].iloc[0])
p1 = float(agg.loc[agg["Complain"] == 1, "churn_rate"].iloc[0])
n0 = int(agg.loc[agg["Complain"] == 0, "customers"].iloc[0])
n1 = int(agg.loc[agg["Complain"] == 1, "customers"].iloc[0])

# ---------------------------------------------------------------------------
# Lift
# ---------------------------------------------------------------------------
lift = p1 / p0
print(f"\nChurn rate Complain=0 : {p0*100:5.2f}%  (n={n0})")
print(f"Churn rate Complain=1 : {p1*100:5.2f}%  (n={n1})")
print(f"Lift (Complain=1 vs 0): {lift:.2f}x")
print(f"Absolute pp difference: {(p1-p0)*100:.2f} percentage points")

# ---------------------------------------------------------------------------
# Two-proportion z-test (manual)
# ---------------------------------------------------------------------------
# H0: p0 == p1 (complaining doesn't change churn probability)
# H1: p0 != p1
# Pooled proportion under H0:
p_pool = (p0 * n0 + p1 * n1) / (n0 + n1)
se = math.sqrt(p_pool * (1 - p_pool) * (1/n0 + 1/n1))
z = (p1 - p0) / se

# Normal CDF approximation (Abramowitz & Stegun) -> two-tailed p-value
def norm_cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))
p_value = 2 * (1 - norm_cdf(abs(z)))

print(f"\nTwo-proportion z-test:")
print(f"  z       = {z:.3f}")
print(f"  p-value = {p_value:.2e}")
# Rule of thumb thresholds for portfolio readability
sig = ("HIGHLY significant (p<0.001)" if p_value < 0.001
       else "significant (p<0.05)" if p_value < 0.05
       else "not significant")
print(f"  verdict = {sig}")

# ---------------------------------------------------------------------------
# Plot
# ---------------------------------------------------------------------------
overall_rate = df["Churn"].mean() * 100
fig, ax = plt.subplots(figsize=(7, 5))
labels = ["Complain = 0\n(no complaint)", "Complain = 1\n(complaint raised)"]
rates  = [p0*100, p1*100]
counts = [n0, n1]
colors = ["#3b82f6", "#ef4444"]

bars = ax.bar(labels, rates, color=colors, edgecolor="white")
ax.axhline(overall_rate, color="#6b7280", linestyle="--", linewidth=1.2,
           label=f"Overall churn ({overall_rate:.2f}%)")

for bar, rate, n in zip(bars, rates, counts):
    ax.text(bar.get_x() + bar.get_width()/2,
            bar.get_height() + 0.8,
            f"{rate:.1f}%\n(n={n})",
            ha="center", va="bottom", fontsize=10)

ax.set_title("H2 — Churn rate by Complain flag", fontsize=13, weight="bold")
ax.set_ylabel("Churn rate (%)")
ax.set_ylim(0, max(rates) * 1.25)
ax.legend()
ax.grid(axis="y", alpha=0.3)
plt.tight_layout()
out_path = OUT_DIR / "h2_churn_by_complain.png"
plt.savefig(out_path, dpi=150)
print(f"\nChart saved: {out_path}")
