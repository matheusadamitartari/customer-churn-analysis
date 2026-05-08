"""
H4 - Does preferred payment mode correlate with churn?

Refined hypothesis: PreferredPaymentMode does not *cause* churn -- it's a
proxy for customer profile. Different payment habits may correlate with
different engagement / commitment levels.

We:
    1. Compute churn rate per payment mode, with n and %
    2. Lift vs overall baseline (16.84%)
    3. Flag any segment with n < 50 as too small to conclude on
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
# Inspect raw values - quick sanity check (some Kaggle versions have label
# duplicates like "COD" + "Cash on Delivery")
# ---------------------------------------------------------------------------
print("Unique PreferredPaymentMode values (raw):")
print(df["PreferredPaymentMode"].value_counts())

# ---------------------------------------------------------------------------
# Churn rate by payment mode
# ---------------------------------------------------------------------------
agg = (df.groupby("PreferredPaymentMode")
         .agg(customers=("Churn","size"),
              churners =("Churn","sum"),
              churn_rate=("Churn","mean"))
         .reset_index())

agg["churn_rate_pct"]    = (agg["churn_rate"] * 100).round(2)
agg["lift_vs_base"]      = (agg["churn_rate"] / overall_rate).round(2)
agg["share_of_base_pct"] = (agg["customers"] / len(df) * 100).round(2)
agg["small_sample_flag"] = agg["customers"] < 50

agg = agg.sort_values("churn_rate_pct", ascending=False).reset_index(drop=True)

print("\n" + "=" * 70)
print(f"H4 - Churn rate by PreferredPaymentMode  (baseline {overall_rate*100:.2f}%)")
print("=" * 70)
cols = ["PreferredPaymentMode","customers","churners",
        "churn_rate_pct","lift_vs_base","share_of_base_pct","small_sample_flag"]
print(agg[cols].to_string(index=False))

# Summary
small = agg[agg["small_sample_flag"]]
if len(small):
    print(f"\n[!] {len(small)} segment(s) flagged with n<50 (insufficient sample):")
    for _, r in small.iterrows():
        print(f"    - {r['PreferredPaymentMode']}: n={int(r['customers'])}")

# ---------------------------------------------------------------------------
# Plot
# ---------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(9, 5.5))
# Color: red for above baseline, blue for below, gray for flagged small n
def color_for(row):
    if row["small_sample_flag"]:
        return "#9ca3af"
    return "#ef4444" if row["churn_rate_pct"] > overall_rate*100 else "#3b82f6"
colors = [color_for(r) for _, r in agg.iterrows()]

bars = ax.bar(agg["PreferredPaymentMode"], agg["churn_rate_pct"],
              color=colors, edgecolor="white")
ax.axhline(overall_rate*100, color="#6b7280", linestyle="--", linewidth=1.2,
           label=f"Baseline ({overall_rate*100:.2f}%)")

for bar, (_, row) in zip(bars, agg.iterrows()):
    label = f"{row['churn_rate_pct']:.1f}%\nn={int(row['customers'])}"
    if row["small_sample_flag"]:
        label += "\n(small n)"
    ax.text(bar.get_x() + bar.get_width()/2,
            bar.get_height() + 0.6,
            label, ha="center", va="bottom", fontsize=9)

ax.set_title("H4 — Churn rate by preferred payment mode", fontsize=13, weight="bold")
ax.set_xlabel("Preferred payment mode")
ax.set_ylabel("Churn rate (%)")
ax.set_ylim(0, max(agg["churn_rate_pct"]) * 1.30)
plt.xticks(rotation=20, ha="right")
ax.legend()
ax.grid(axis="y", alpha=0.3)
plt.tight_layout()
out_path = OUT_DIR / "h4_churn_by_payment.png"
plt.savefig(out_path, dpi=150)
print(f"\nChart saved: {out_path}")
