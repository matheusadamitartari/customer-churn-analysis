"""
H5 - Does CashbackAmount retain customers?

Compare the CashbackAmount distribution between churners (Churn=1) and
non-churners (Churn=0). If higher cashback retains customers, churners
should sit on a lower cashback distribution.

Stats:
    - Mean, median, std, n per group
    - Welch's t-test approximation (manual, no scipy):
        t = (m0 - m1) / sqrt(s0^2/n0 + s1^2/n1)
        df via Welch-Satterthwaite, p-value via normal approx for large df
    - Cliff's delta is overkill here -- just report mean diff and t.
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

stayers  = df.loc[df["Churn"] == 0, "CashbackAmount"]
churners = df.loc[df["Churn"] == 1, "CashbackAmount"]

# ---------------------------------------------------------------------------
# Descriptives
# ---------------------------------------------------------------------------
def stats(s):
    return {
        "n":      len(s),
        "mean":   round(s.mean(), 2),
        "median": round(s.median(), 2),
        "std":    round(s.std(), 2),
        "p25":    round(s.quantile(0.25), 2),
        "p75":    round(s.quantile(0.75), 2),
    }

print("=" * 70)
print("H5 - CashbackAmount: stayers vs churners")
print("=" * 70)
desc = pd.DataFrame({"stayers (Churn=0)": stats(stayers),
                     "churners (Churn=1)": stats(churners)})
print(desc)

mean_diff = stayers.mean() - churners.mean()
print(f"\nMean diff (stayers - churners): {mean_diff:+.2f}")
print(f"  -> stayers have {'HIGHER' if mean_diff>0 else 'LOWER'} cashback on average")

# ---------------------------------------------------------------------------
# Welch's t-test (manual)
# ---------------------------------------------------------------------------
m0, m1 = stayers.mean(), churners.mean()
s0, s1 = stayers.std(ddof=1), churners.std(ddof=1)
n0, n1 = len(stayers), len(churners)

se   = math.sqrt(s0**2 / n0 + s1**2 / n1)
t    = (m0 - m1) / se
# Welch-Satterthwaite df
num  = (s0**2/n0 + s1**2/n1) ** 2
den  = (s0**2/n0)**2 / (n0-1) + (s1**2/n1)**2 / (n1-1)
df_w = num / den

# For df large enough (here ~5000+), normal approx is fine
def norm_cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))
p_value = 2 * (1 - norm_cdf(abs(t)))

print(f"\nWelch's t-test (mean cashback: stayers vs churners):")
print(f"  t       = {t:.3f}")
print(f"  df      = {df_w:.0f}")
print(f"  p-value = {p_value:.2e}")
sig = ("HIGHLY significant (p<0.001)" if p_value < 0.001
       else "significant (p<0.05)" if p_value < 0.05
       else "not significant")
print(f"  verdict = {sig}")

# Effect size: Cohen's d (pooled std)
sd_pool = math.sqrt(((n0-1)*s0**2 + (n1-1)*s1**2) / (n0+n1-2))
d = mean_diff / sd_pool
print(f"\nCohen's d (effect size) = {d:+.3f}")
print("  guideline: 0.2=small, 0.5=medium, 0.8=large")

# ---------------------------------------------------------------------------
# Plots: side-by-side boxplot + overlapping histograms
# ---------------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(13, 5))

# Boxplot
axes[0].boxplot([stayers, churners], labels=["Stayers\n(Churn=0)",
                                              "Churners\n(Churn=1)"],
                patch_artist=True,
                boxprops=dict(facecolor="#3b82f6", color="#1e3a8a"),
                medianprops=dict(color="white"))
axes[0].set_title("CashbackAmount distribution by churn status",
                  fontsize=12, weight="bold")
axes[0].set_ylabel("CashbackAmount")
axes[0].grid(axis="y", alpha=0.3)

# Overlapping histograms (normalized so the groups are comparable)
axes[1].hist(stayers,  bins=40, alpha=0.55, color="#3b82f6",
             label=f"Stayers (n={n0})",  density=True)
axes[1].hist(churners, bins=40, alpha=0.55, color="#ef4444",
             label=f"Churners (n={n1})", density=True)
axes[1].axvline(stayers.mean(),  color="#1e3a8a", linestyle="--", linewidth=1)
axes[1].axvline(churners.mean(), color="#7f1d1d", linestyle="--", linewidth=1)
axes[1].set_title("CashbackAmount density by churn status",
                  fontsize=12, weight="bold")
axes[1].set_xlabel("CashbackAmount")
axes[1].set_ylabel("Density")
axes[1].legend()
axes[1].grid(axis="y", alpha=0.3)

plt.suptitle("H5 — Does CashbackAmount retain customers?",
             fontsize=13, weight="bold")
plt.tight_layout()
out_path = OUT_DIR / "h5_cashback_distribution.png"
plt.savefig(out_path, dpi=150)
print(f"\nChart saved: {out_path}")
