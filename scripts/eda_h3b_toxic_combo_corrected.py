"""
H3 (corrected) - Toxic combo with the corrected SatisfactionScore direction.

Empirical inspection in H3 showed that churn rate increases monotonically
with SatisfactionScore (corr +0.10), meaning higher score = MORE dissatisfied
in this dataset, not less. The original H3 filter `Sat <= 2` was therefore
selecting the *happy* customers.

This script runs both versions side-by-side so the README can show the
analytical reasoning trail.
"""
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
CSV_PATH    = PROJECT_DIR / "ecommerce_churn_v2.csv"
OUT_DIR     = PROJECT_DIR / "outputs" / "eda"
OUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(CSV_PATH)
overall_rate = df["Churn"].mean()

# ---------------------------------------------------------------------------
# Both versions of the combo
# ---------------------------------------------------------------------------
mask_low_tenure = df["Tenure"] <= 6
mask_complained = df["Complain"] == 1
mask_sat_low    = df["SatisfactionScore"] <= 2     # original (HAPPY customers)
mask_sat_high   = df["SatisfactionScore"] >= 4     # corrected (UNHAPPY customers)

combo_original  = df[mask_low_tenure & mask_sat_low  & mask_complained]
combo_corrected = df[mask_low_tenure & mask_sat_high & mask_complained]

# Reference points
no_sat_filter   = df[mask_low_tenure & mask_complained]   # ignore Sat entirely

rows = [
    ("Overall (baseline)",                               df),
    ("Tenure<=6 & Complain=1 (no Sat filter)",           no_sat_filter),
    ("Original combo (Tenure<=6 & Sat<=2 & Complain=1)", combo_original),
    ("Corrected combo (Tenure<=6 & Sat>=4 & Complain=1)",combo_corrected),
]

summary = pd.DataFrame([
    {"segment": name,
     "n": len(sub),
     "churn_rate_pct": round(sub["Churn"].mean()*100, 2),
     "lift_vs_base":   round(sub["Churn"].mean()/overall_rate, 2)}
    for name, sub in rows
])

print("=" * 70)
print("H3 - Original vs Corrected toxic combo")
print("=" * 70)
print(summary.to_string(index=False))

# ---------------------------------------------------------------------------
# Plot - side-by-side bars
# ---------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 5.5))
colors = ["#9ca3af", "#3b82f6", "#f59e0b", "#ef4444"]
bars = ax.bar(range(len(summary)), summary["churn_rate_pct"], color=colors)
ax.set_xticks(range(len(summary)))
ax.set_xticklabels(summary["segment"], rotation=15, ha="right", fontsize=9)
ax.axhline(overall_rate*100, color="#6b7280", linestyle="--", linewidth=1.2,
           label=f"Baseline ({overall_rate*100:.2f}%)")

for bar, (_, row) in zip(bars, summary.iterrows()):
    ax.text(bar.get_x() + bar.get_width()/2,
            bar.get_height() + 1.0,
            f"{row['churn_rate_pct']:.1f}%\nn={int(row['n'])}",
            ha="center", va="bottom", fontsize=9)

ax.set_title("H3 — Original vs corrected toxic combo (after data-quality fix)",
             fontsize=13, weight="bold")
ax.set_ylabel("Churn rate (%)")
ax.set_ylim(0, max(summary["churn_rate_pct"]) * 1.25)
ax.legend(loc="upper left")
ax.grid(axis="y", alpha=0.3)
plt.tight_layout()
out_path = OUT_DIR / "h3b_toxic_combo_corrected.png"
plt.savefig(out_path, dpi=150)
print(f"\nChart saved: {out_path}")
