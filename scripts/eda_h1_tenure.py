"""
H1 - Is Tenure the main churn driver?

Bins: 0-3, 3-6, 6-12, 12-24, 24+ months. Right-edge inclusive so a customer
with exactly 3 months of tenure falls in 0-3 (typical onboarding cutoff).
"""
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
CSV_PATH    = PROJECT_DIR / "ecommerce_churn_v2.csv"
OUT_DIR     = PROJECT_DIR / "outputs" / "eda"
OUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(CSV_PATH)

# ---------------------------------------------------------------------------
# Bin Tenure
# ---------------------------------------------------------------------------
# pd.cut with right=True (default) -> intervals are (a, b]. We add -0.001 as
# the left edge so Tenure=0 is captured in the first bin.
bins   = [-0.001, 3, 6, 12, 24, df["Tenure"].max()]
labels = ["0-3", "3-6", "6-12", "12-24", "24+"]
df["TenureBucket"] = pd.cut(df["Tenure"], bins=bins, labels=labels)

# Aggregate: count, churn count, churn rate
agg = (
    df.groupby("TenureBucket", observed=True)
      .agg(customers=("Churn", "size"),
           churners =("Churn", "sum"),
           churn_rate=("Churn", "mean"))
      .reset_index()
)
agg["churn_rate_pct"] = (agg["churn_rate"] * 100).round(2)
agg["share_of_base_pct"] = (agg["customers"] / len(df) * 100).round(2)

overall_rate = df["Churn"].mean() * 100

print("=" * 70)
print("H1 - Churn rate by Tenure bucket")
print("=" * 70)
print(f"Overall churn rate (baseline): {overall_rate:.2f}%\n")
print(agg[["TenureBucket","customers","churners",
          "churn_rate_pct","share_of_base_pct"]].to_string(index=False))

# Lift vs baseline
print("\nLift vs overall churn rate:")
for _, row in agg.iterrows():
    lift = row["churn_rate_pct"] / overall_rate
    print(f"  {row['TenureBucket']:6s}  churn={row['churn_rate_pct']:5.2f}%  "
          f"lift={lift:.2f}x")

# ---------------------------------------------------------------------------
# Plot
# ---------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(agg["TenureBucket"].astype(str), agg["churn_rate_pct"],
              color="#3b82f6", edgecolor="white")
ax.axhline(overall_rate, color="#ef4444", linestyle="--", linewidth=1.2,
           label=f"Overall churn ({overall_rate:.2f}%)")

# Annotate each bar with churn % and customer count
for bar, (_, row) in zip(bars, agg.iterrows()):
    ax.text(bar.get_x() + bar.get_width()/2,
            bar.get_height() + 0.6,
            f"{row['churn_rate_pct']:.1f}%\n(n={int(row['customers'])})",
            ha="center", va="bottom", fontsize=9)

ax.set_title("H1 — Churn rate by Tenure bucket", fontsize=13, weight="bold")
ax.set_xlabel("Tenure (months)")
ax.set_ylabel("Churn rate (%)")
ax.set_ylim(0, max(agg["churn_rate_pct"]) * 1.25)
ax.legend()
ax.grid(axis="y", alpha=0.3)
plt.tight_layout()
out_path = OUT_DIR / "h1_churn_by_tenure.png"
plt.savefig(out_path, dpi=150)
print(f"\nChart saved: {out_path}")
