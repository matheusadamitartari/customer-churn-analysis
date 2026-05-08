"""
Customer Churn Analysis - E-commerce Platform
Step 1 of pipeline: clean the raw Kaggle e-commerce churn dataset and
export a Tableau-ready CSV.

Why this script exists
----------------------
The first cleaning attempt produced a CSV in which 8 numeric columns came
out as STRING when loaded into Tableau. Root cause: NaNs were exported as
literal text ("NaN") and Tableau promotes the entire column to string when
it sees a single non-numeric value.

This v2 fixes that by:
    1. Imputing NaNs in Python (median or mean, justified per column)
    2. Casting types explicitly before writing
    3. Exporting with na_rep="" so Tableau cannot misread missing values

It also consolidates duplicated category labels in PreferredPaymentMode
(see Step 8 below) -- a data-quality issue spotted during EDA H4.

Author: Matheus (Operação Virada 2026)
"""

import pandas as pd
from pathlib import Path

# ---------------------------------------------------------------------------
# 0. Paths
# ---------------------------------------------------------------------------
PROJECT_DIR = Path(__file__).resolve().parent
SOURCE_XLSX = PROJECT_DIR / "E Commerce Dataset.xlsx"
OUTPUT_CSV  = PROJECT_DIR / "ecommerce_churn_v2.csv"

# ---------------------------------------------------------------------------
# 1. Load raw data
# ---------------------------------------------------------------------------
# The Kaggle file has two sheets: "Data Dict" (data dictionary) and "E Comm"
# (the actual records). We only need "E Comm".
df = pd.read_excel(SOURCE_XLSX, sheet_name="E Comm")

print("=" * 70)
print("STEP 1 - INITIAL EDA")
print("=" * 70)
print(f"Shape: {df.shape}")
print("\nDtypes:")
print(df.dtypes)
print("\nNulls per column:")
print(df.isnull().sum())
print("\nDescribe:")
print(df.describe().T)

# ---------------------------------------------------------------------------
# 2. Target columns that must be numeric in the final CSV
# ---------------------------------------------------------------------------
NUMERIC_TARGET_COLS = [
    "Tenure",
    "WarehouseToHome",
    "HourSpendOnApp",
    "OrderAmountHikeFromlastYear",
    "CouponUsed",
    "OrderCount",
    "DaySinceLastOrder",
    "CashbackAmount",
]

# ---------------------------------------------------------------------------
# 3. Diagnostic - confirm no hidden strings before imputing
# ---------------------------------------------------------------------------
# This is the sanity check that catches the v1 problem at the source.
# If any of these columns contained text values, pd.to_numeric would warn us.
print("\n" + "=" * 70)
print("STEP 2 - DIAGNOSTIC")
print("=" * 70)
for col in NUMERIC_TARGET_COLS:
    coerced = pd.to_numeric(df[col], errors="coerce")
    new_nans = coerced.isna().sum() - df[col].isna().sum()
    print(f"{col:32s} | dtype={str(df[col].dtype):8s} | "
          f"nulls={df[col].isna().sum():4d} | "
          f"non-numeric strings={new_nans}")

# ---------------------------------------------------------------------------
# 4. Imputation - per-column decision, justified inline
# ---------------------------------------------------------------------------
# Decision rule (agreed with project owner):
#   - skew > 1     -> median (robust to outliers / heavy right tail)
#   - |skew| < 0.5 -> mean   (distribution is approximately symmetric)
#   - 0.5..1       -> median (safer default, count-like data)
#   - %nulls > 30  -> dropna (none of these columns hit that threshold)

print("\n" + "=" * 70)
print("STEP 3 - IMPUTATION")
print("=" * 70)

# Tenure - skew 0.74, moderate right skew. Median.
df["Tenure"] = df["Tenure"].fillna(df["Tenure"].median())

# WarehouseToHome - skew 1.62, strong right skew (max 127km is an outlier).
# Median resists the long tail.
df["WarehouseToHome"] = df["WarehouseToHome"].fillna(df["WarehouseToHome"].median())

# HourSpendOnApp - skew -0.03, essentially symmetric (range 0..5).
# Mean is the textbook choice for symmetric distributions.
df["HourSpendOnApp"] = df["HourSpendOnApp"].fillna(df["HourSpendOnApp"].mean())

# OrderAmountHikeFromlastYear - skew 0.79, right-skewed integer-like values.
df["OrderAmountHikeFromlastYear"] = df["OrderAmountHikeFromlastYear"].fillna(
    df["OrderAmountHikeFromlastYear"].median()
)

# CouponUsed - skew 2.55, count column with very long right tail.
# Median = 1, which is the typical user behaviour.
df["CouponUsed"] = df["CouponUsed"].fillna(df["CouponUsed"].median())

# OrderCount - skew 2.20, count column. Same reasoning as CouponUsed.
df["OrderCount"] = df["OrderCount"].fillna(df["OrderCount"].median())

# DaySinceLastOrder - skew 1.19, right-skewed.
df["DaySinceLastOrder"] = df["DaySinceLastOrder"].fillna(df["DaySinceLastOrder"].median())

# CashbackAmount - 0 nulls in the source, no imputation needed.
# Listed here only so the next reader knows it was reviewed and not skipped.

assert df[NUMERIC_TARGET_COLS].isna().sum().sum() == 0, "There are still nulls!"
print("All 8 target columns imputed. Remaining nulls: 0")

# ---------------------------------------------------------------------------
# 5. Type casting
# ---------------------------------------------------------------------------
# pd.to_numeric with errors="raise" makes the script fail loud if anything
# unexpected slipped through (defensive).
print("\n" + "=" * 70)
print("STEP 4 - TYPE CASTING")
print("=" * 70)

# Float columns (continuous metrics)
for col in ["WarehouseToHome", "HourSpendOnApp", "CashbackAmount"]:
    df[col] = pd.to_numeric(df[col], errors="raise").astype("float64")

# Integer-like columns. After median imputation of integer counts the values
# are already whole numbers, so we can safely cast to int.
for col in ["Tenure", "OrderAmountHikeFromlastYear", "CouponUsed",
            "OrderCount", "DaySinceLastOrder"]:
    df[col] = pd.to_numeric(df[col], errors="raise").astype("int64")

print("Final dtypes for the 8 target columns:")
print(df[NUMERIC_TARGET_COLS].dtypes)

# ---------------------------------------------------------------------------
# 6. Final validation
# ---------------------------------------------------------------------------
print("\n" + "=" * 70)
print("STEP 5 - FINAL VALIDATION")
print("=" * 70)
print("\ndf.info():")
df.info()
print("\ndf.describe():")
print(df.describe().T)

# ---------------------------------------------------------------------------
# 7. Business sanity check
# ---------------------------------------------------------------------------
print("\n" + "=" * 70)
print("STEP 6 - BUSINESS SANITY CHECK")
print("=" * 70)

churn_rate = df["Churn"].mean() * 100
print(f"Overall churn rate           : {churn_rate:5.2f}%")
print(f"Mean Tenure (months)         : {df['Tenure'].mean():5.2f}")
print(f"Median Tenure (months)       : {df['Tenure'].median():5.0f}")
print(f"Mean WarehouseToHome (km?)   : {df['WarehouseToHome'].mean():5.2f}")
print(f"Mean HourSpendOnApp          : {df['HourSpendOnApp'].mean():5.2f}")
print(f"Mean CashbackAmount          : {df['CashbackAmount'].mean():5.2f}")
print(f"Mean OrderCount              : {df['OrderCount'].mean():5.2f}")
print(f"Mean DaySinceLastOrder       : {df['DaySinceLastOrder'].mean():5.2f}")
print(f"Unique CustomerIDs / total   : {df['CustomerID'].nunique()} / {len(df)}")

# ---------------------------------------------------------------------------
# 7b. Categorical consolidation - PreferredPaymentMode duplicate labels
# ---------------------------------------------------------------------------
# The raw dataset has two pairs of labels that refer to the same payment
# method but were captured inconsistently (likely from different intake
# systems or app versions):
#   - "COD"          and "Cash on Delivery"
#   - "Credit Card"  and "CC"
#
# We collapse them at the source so every downstream analysis works with a
# single canonical label per payment method (single source of truth).
PAYMENT_LABEL_MAP = {
    "Cash on Delivery": "COD",
    "CC":               "Credit Card",
}
before = df["PreferredPaymentMode"].value_counts().to_dict()
df["PreferredPaymentMode"] = df["PreferredPaymentMode"].replace(PAYMENT_LABEL_MAP)
after = df["PreferredPaymentMode"].value_counts().to_dict()

print("\n" + "=" * 70)
print("STEP 7b - PaymentMode label consolidation")
print("=" * 70)
print(f"Before: {before}")
print(f"After : {after}")

# ---------------------------------------------------------------------------
# 8. Export
# ---------------------------------------------------------------------------
# na_rep="" is critical: even though we have 0 NaNs left, this guarantees
# that any future NaN would be written as an empty cell (numeric-friendly)
# instead of the literal string "NaN" that broke v1.
df.to_csv(OUTPUT_CSV, index=False, na_rep="")
print(f"\nExported to: {OUTPUT_CSV}")
print(f"Rows written: {len(df)}  |  Columns: {len(df.columns)}")
