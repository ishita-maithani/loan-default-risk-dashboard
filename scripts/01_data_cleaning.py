import os
import numpy as np
import pandas as pd

# ==============================================================================
# PART A: GENERATE DOMAIN-CALIBRATED RAW INDIAN RETAIL LOAN DATASET
# ==============================================================================
os.makedirs("data/raw", exist_ok=True)
os.makedirs("data/processed", exist_ok=True)

RAW_PATH = "data/raw/loans_raw.csv"
CLEAN_PATH = "data/processed/loans_cleaned.csv"

np.random.seed(42)
N = 25000

# 1. Geography: Indian States & City Tiers
states = [
    "Maharashtra", "Karnataka", "Tamil Nadu", "Delhi", "Uttar Pradesh",
    "Gujarat", "Telangana", "Rajasthan", "West Bengal", "Uttarakhand",
    "Madhya Pradesh", "Kerala", "Haryana", "Punjab", "Bihar"
]
state_weights = [0.16, 0.12, 0.10, 0.09, 0.09, 0.08, 0.07, 0.06, 0.06, 0.03, 0.04, 0.04, 0.03, 0.02, 0.01]
raw_states = np.random.choice(states, size=N, p=state_weights)

city_tiers = np.random.choice(
    ["Tier-1 Metro", "Tier-2 Emerging", "Tier-3 Semi-Urban/Rural"],
    size=N,
    p=[0.45, 0.35, 0.20]
)

# 2. Loan Products (Secured vs Unsecured)
loan_types = np.random.choice(
    ["Personal Loan", "Consumer Durable", "Home Loan", "Auto Loan", "Loan Against Property"],
    size=N,
    p=[0.34, 0.18, 0.22, 0.16, 0.10]
)
loan_categories = np.where(
    np.isin(loan_types, ["Personal Loan", "Consumer Durable"]),
    "Unsecured",
    "Secured"
)

# 3. Employment & Income (INR)
emp_types = np.random.choice(
    ["Salaried", "Self-Employed", "Business Owner"],
    size=N,
    p=[0.62, 0.24, 0.14]
)

# Annual income log-normally distributed in INR (approx ₹2.4L to ₹45L)
annual_income = np.round(np.random.lognormal(mean=13.55, sigma=0.58, size=N), -3)
annual_income = np.clip(annual_income, 240000, 5000000)
net_monthly_income = np.round((annual_income / 12.0) * np.random.uniform(0.82, 0.92, size=N), 0)

# Employment tenure in years
emp_length_years = np.round(np.random.exponential(scale=4.5, size=N), 1)
emp_length_years = np.clip(emp_length_years, 0.2, 25.0)

# 4. CIBIL Score (300 - 900) correlated slightly with income & tenure
base_cibil = np.random.normal(loc=725, scale=58, size=N) + (emp_length_years * 1.2)
cibil_score = np.clip(np.round(base_cibil), 350, 890).astype(int)

# 5. Sanctioned Loan Amount, Tenure, Interest Rate & Proposed EMI (INR)
loan_amount = np.zeros(N)
tenure_months = np.zeros(N, dtype=int)
interest_rate = np.zeros(N)

for i, ltype in enumerate(loan_types):
    inc = annual_income[i]
    if ltype == "Consumer Durable":
        loan_amount[i] = np.round(np.random.uniform(25000, min(180000, inc * 0.25)), -2)
        tenure_months[i] = np.random.choice([6, 9, 12, 18, 24])
        interest_rate[i] = np.round(np.random.uniform(13.0, 18.5), 2)
    elif ltype == "Personal Loan":
        loan_amount[i] = np.round(np.random.uniform(100000, min(1500000, inc * 0.85)), -3)
        tenure_months[i] = np.random.choice([12, 24, 36, 48, 60])
        interest_rate[i] = np.round(np.random.uniform(11.5, 19.0), 2)
    elif ltype == "Auto Loan":
        loan_amount[i] = np.round(np.random.uniform(350000, min(2200000, inc * 1.2)), -3)
        tenure_months[i] = np.random.choice([36, 48, 60, 72])
        interest_rate[i] = np.round(np.random.uniform(8.75, 11.5), 2)
    elif ltype == "Loan Against Property":
        loan_amount[i] = np.round(np.random.uniform(1200000, min(7500000, inc * 2.8)), -4)
        tenure_months[i] = np.random.choice([60, 84, 120, 180])
        interest_rate[i] = np.round(np.random.uniform(9.5, 12.5), 2)
    else:  # Home Loan
        loan_amount[i] = np.round(np.random.uniform(2000000, min(12000000, inc * 4.2)), -4)
        tenure_months[i] = np.random.choice([120, 180, 240, 300])
        interest_rate[i] = np.round(np.random.uniform(8.35, 9.85), 2)

# Standard reducing-balance EMI formula: P * r * (1+r)^n / ((1+r)^n - 1)
monthly_r = (interest_rate / 12.0) / 100.0
proposed_emi = np.round(
    loan_amount * monthly_r * ((1 + monthly_r) ** tenure_months) / (((1 + monthly_r) ** tenure_months) - 1),
    0
)

# Existing monthly EMIs
existing_monthly_emis = np.round(
    net_monthly_income * np.random.beta(a=2.0, b=6.5, size=N) * 0.75,
    0
)

# Collateral Value (Only for Secured Loans; NaN for Unsecured)
collateral_value = np.where(
    loan_categories == "Secured",
    np.round(loan_amount / np.random.uniform(0.60, 0.86, size=N), -3),
    np.nan
)

# 6. Disbursal Dates (Jan 2024 - Sep 2026)
date_range = pd.date_range(start="2024-01-01", end="2026-09-30", freq="D")
issue_dates = np.random.choice(date_range, size=N)

# 7. Realistic Default Probability (Driven by CIBIL, FOIR, Loan Type, Tenure)
true_foir = ((existing_monthly_emis + proposed_emi) / net_monthly_income) * 100

risk_logit = (
    -4.6
    + np.where(cibil_score < 650, 2.15, np.where(cibil_score < 700, 1.15, np.where(cibil_score < 750, 0.35, -0.45)))
    + np.where(true_foir > 60, 1.55, np.where(true_foir > 50, 0.75, -0.20))
    + np.where(loan_categories == "Unsecured", 0.65, -0.35)
    + np.where(emp_length_years < 2.0, 0.55, 0.0)
    + np.where(city_tiers == "Tier-3 Semi-Urban/Rural", 0.25, 0.0)
)
default_prob = 1 / (1 + np.exp(-risk_logit))
default_flag = np.random.binomial(1, default_prob)

# Assign RBI DPD Status aligned with default_flag
dpd_status = np.full(N, "Standard (0 DPD)", dtype=object)
non_default_idx = np.where(default_flag == 0)[0]
sma_choices = np.random.choice(
    ["Standard (0 DPD)", "SMA-0 (1-30 DPD)", "SMA-1 (31-60 DPD)", "SMA-2 (61-90 DPD)"],
    size=len(non_default_idx),
    p=[0.88, 0.06, 0.04, 0.02]
)
dpd_status[non_default_idx] = sma_choices
dpd_status[default_flag == 1] = "NPA (90+ DPD)"

# Assemble Raw DataFrame
df_raw = pd.DataFrame({
    "loan_id": [f"LN-{10001 + i}" for i in range(N)],
    "issue_date": pd.to_datetime(issue_dates).strftime("%d-%m-%Y"),  # Non-standard DD-MM-YYYY raw format
    "state": raw_states,
    "city_tier": city_tiers,
    "loan_category": loan_categories,
    "loan_type": loan_types,
    "employment_type": emp_types,
    "emp_length_years": emp_length_years,
    "annual_income": annual_income,
    "net_monthly_income": net_monthly_income,
    "cibil_score": cibil_score,
    "loan_amount": loan_amount,
    "collateral_value": collateral_value,
    "tenure_months": tenure_months,
    "interest_rate": interest_rate,
    "existing_monthly_emis": existing_monthly_emis,
    "proposed_emi": proposed_emi,
    "dpd_status": dpd_status,
    "default_flag": default_flag
})

# Inject Realistic Raw Data Messiness (Missing values, string whitespace, outliers)
missing_emp_idx = np.random.choice(df_raw.index, size=int(0.07 * N), replace=False)
df_raw.loc[missing_emp_idx, "emp_length_years"] = np.nan

missing_emi_idx = np.random.choice(df_raw.index, size=int(0.015 * N), replace=False)
df_raw.loc[missing_emi_idx, "existing_monthly_emis"] = np.nan

messy_str_idx = np.random.choice(df_raw.index, size=int(0.05 * N), replace=False)
df_raw.loc[messy_str_idx, "state"] = "  " + df_raw.loc[messy_str_idx, "state"].str.lower() + " "
df_raw.loc[messy_str_idx, "employment_type"] = df_raw.loc[messy_str_idx, "employment_type"].str.upper()

outlier_idx = np.random.choice(df_raw.index, size=int(0.005 * N), replace=False)
df_raw.loc[outlier_idx, "existing_monthly_emis"] = df_raw.loc[outlier_idx, "net_monthly_income"] * 1.15

df_raw.to_csv(RAW_PATH, index=False)
print(f"[PART A] Raw dataset created: {RAW_PATH} ({df_raw.shape[0]:,} rows)")


# ==============================================================================
# PART B: DATA QUALITY AUDIT, CLEANING & FEATURE ENGINEERING
# ==============================================================================
print("\n--- STEP 1: DATA QUALITY AUDIT ---")
df = pd.read_csv(RAW_PATH)
print(f"Duplicate loan_ids: {df['loan_id'].duplicated().sum()}")
print("Missing values before cleaning:")
print(df.isnull().sum()[df.isnull().sum() > 0])

# Check if missing emp_length_years carries risk signal before imputing
miss_emp_def = df[df["emp_length_years"].isnull()]["default_flag"].mean() * 100
known_emp_def = df[df["emp_length_years"].notnull()]["default_flag"].mean() * 100
print(f"\nDefault Rate -> Missing Emp Tenure: {miss_emp_def:.2f}% vs Known Emp Tenure: {known_emp_def:.2f}%")

# 2. Standardize Text Strings & ISO Dates (YYYY-MM-DD)
for col in ["state", "city_tier", "loan_category", "loan_type", "employment_type", "dpd_status"]:
    df[col] = df[col].astype(str).str.strip()

df["state"] = df["state"].str.title()
df["employment_type"] = df["employment_type"].str.title().replace({"Self-Employed": "Self-Employed"})
df["issue_date"] = pd.to_datetime(df["issue_date"], format="%d-%m-%Y").dt.strftime("%Y-%m-%d")

# 3. Handle Missing Values
# Impute missing existing_monthly_emis using median by income level
df["existing_monthly_emis"] = df["existing_monthly_emis"].fillna(df["existing_monthly_emis"].median())

# Preserve missing emp_length_years as -1 so "Unknown" remains an explicit risk segment
df["emp_length_years"] = df["emp_length_years"].fillna(-1)

# 4. Compute Stage 1 KPI Dictionary Ratios & Treat Outliers
# FOIR = ((Existing_EMIs + Proposed_EMI) / Net_Monthly_Income) * 100
raw_foir = ((df["existing_monthly_emis"] + df["proposed_emi"]) / df["net_monthly_income"]) * 100
df["high_foir_outlier_flag"] = (raw_foir > 100).astype(int)
df["foir_pct"] = np.clip(raw_foir, 0, 100).round(2)

# Loan-to-Income (LTI) Ratio = Loan_Amount / Annual_Income
df["lti_ratio"] = (df["loan_amount"] / df["annual_income"]).round(2)

# Loan-to-Value (LTV) Ratio = (Loan_Amount / Collateral_Value) * 100 (Secured Loans Only)
df["ltv_ratio"] = np.where(
    df["loan_category"] == "Secured",
    ((df["loan_amount"] / df["collateral_value"]) * 100).round(2),
    np.nan
)

# 5. Engineer Standardized Stage 1 Analytical Bands
# Income Bracket (< ₹5L, ₹5L–₹10L, ₹10L–₹20L, ₹20L+)
income_bins = [0, 500000, 1000000, 2000000, np.inf]
income_labels = ["< ₹5L", "₹5L–₹10L", "₹10L–₹20L", "₹20L+"]
df["income_bracket"] = pd.cut(df["annual_income"], bins=income_bins, labels=income_labels)

# CIBIL Score Band (<650, 650–699, 700–749, 750+)
cibil_bins = [0, 649, 699, 749, 900]
cibil_labels = ["<650", "650–699", "700–749", "750+"]
df["cibil_score_band"] = pd.cut(df["cibil_score"], bins=cibil_bins, labels=cibil_labels)

# FOIR Risk Band (<=40% Healthy, 41%-55% Watch, >55% High Risk)
foir_bins = [-0.1, 40.0, 55.0, 100.0]
foir_labels = ["<= 40% (Healthy)", "41%–55% (Watch)", "> 55% (High Risk)"]
df["foir_band"] = pd.cut(df["foir_pct"], bins=foir_bins, labels=foir_labels)

# Employment History Band
def map_emp_band(yrs):
    if yrs < 0:
        return "Unknown"
    elif yrs < 2:
        return "< 2 Years"
    elif yrs <= 5:
        return "2–5 Years"
    elif yrs <= 9:
        return "6–9 Years"
    else:
        return "10+ Years"

df["emp_history_band"] = df["emp_length_years"].apply(map_emp_band)

# 6. Order Columns Cleanly & Export
final_cols = [
    "loan_id", "issue_date", "state", "city_tier", "loan_category", "loan_type",
    "employment_type", "emp_length_years", "emp_history_band",
    "annual_income", "net_monthly_income", "income_bracket",
    "cibil_score", "cibil_score_band", "loan_amount", "collateral_value", "ltv_ratio",
    "tenure_months", "interest_rate", "existing_monthly_emis", "proposed_emi",
    "foir_pct", "foir_band", "lti_ratio", "high_foir_outlier_flag",
    "dpd_status", "default_flag"
]
df_clean = df[final_cols]
df_clean.to_csv(CLEAN_PATH, index=False)

# 7. Final Validation Summary
total_disbursed_cr = df_clean["loan_amount"].sum() / 1e7
ead_cr = df_clean[df_clean["default_flag"] == 1]["loan_amount"].sum() / 1e7
default_rate = df_clean["default_flag"].mean() * 100

print("\n--- STEP 2: POST-CLEANING SUMMARY (STAGE 1 ALIGNED) ---")
print(f"Saved Cleaned File: {CLEAN_PATH} ({df_clean.shape[0]:,} rows x {df_clean.shape[1]} cols)")
print(f"Total Disbursed Amount: ₹{total_disbursed_cr:,.2f} Crores")
print(f"Exposure at Default (EAD): ₹{ead_cr:,.2f} Crores")
print(f"Portfolio Default Rate: {default_rate:.2f}%")
print("\nDefault Rate by Loan Category:")
print((df_clean.groupby("loan_category")["default_flag"].mean() * 100).round(2))