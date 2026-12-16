# Stage 1: KPI Dictionary — Loan Default Risk Dashboard

This document defines the standardized metrics, formulas, and Indian retail banking risk thresholds used across SQL views and Power BI DAX measures.

| KPI / Metric Name | Category | Business Definition | Exact Formula | Unit / Format | Risk Benchmark / Action Threshold |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Total Applications** | Volume | Total number of sanctioned/disbursed loan accounts in the portfolio. | `COUNT(loan_id)` | Integer (`#,##0`) | Portfolio baseline |
| **Total Disbursed Amount** | Volume | Total principal value of all loans disbursed across segments. | `SUM(loan_amount)` | Currency (`₹ Lakhs / Crores`) | Portfolio baseline |
| **Defaulted Loans** | Risk Volume | Count of loan accounts classified as Default (90+ Days Past Due / NPA). | `COUNT(loan_id) WHERE default_flag = 1` | Integer (`#,##0`) | Tracked monthly for slippage spikes |
| **Default Rate (%)** | Core Risk | Percentage of total disbursed loans that entered default. | `(Defaulted Loans / Total Applications) * 100` | Percentage (`0.00%`) | `> 5.0%` on unsecured retail signals portfolio stress |
| **Exposure at Default (EAD)** | Financial Risk | Total rupee principal value locked in defaulted loan accounts (Amount at Risk). | `SUM(loan_amount) WHERE default_flag = 1` | Currency (`₹ Lakhs / Crores`) | Primary financial loss metric for leadership |
| **FOIR (Fixed Obligation to Income Ratio)** | Affordability | Proportion of net monthly income consumed by existing EMIs plus the proposed loan EMI. | `((Existing_EMIs + Proposed_EMI) / Net_Monthly_Income) * 100` | Percentage (`0.0%`) | `<= 40%`: Healthy; `41%–55%`: Watch; `> 55%`: High Risk |
| **Loan-to-Income (LTI) Ratio** | Leverage | Ratio of sanctioned loan principal to the borrower's gross annual income. | `Loan_Amount / Annual_Income` | Multiplier (`0.00x`) | `> 0.60x` on unsecured loans indicates over-leveraging |
| **Loan-to-Value (LTV) Ratio** | Collateral | Loan amount expressed as a percentage of pledged property/asset value (secured loans only). | `(Loan_Amount / Collateral_Value) * 100` | Percentage (`0.0%`) | RBI housing LTV cap: `75%–90%` by ticket size |
| **CIBIL Score Band** | Creditworthiness | Standardized grouping of applicant bureau score (300–900 scale). | `<650` (Very High), `650–699` (High), `700–749` (Moderate), `750+` (Prime) | Categorical Band | `< 680` triggers mandatory underwriting scrutiny |
| **Composite Risk Score** | Risk Scoring | Rule-based 0–100 score aggregating CIBIL, FOIR, loan type, and employment tenure. | Weighted SQL `CASE WHEN` sum (`0` to `100`) | Integer (`0–100`) | `0–35`: Low; `36–64`: Medium; `65–100`: High (Manual Review) |
| **Manual Review Capture Rate (%)** | Decision Impact | Share of all actual defaults successfully caught by the selected Risk Score cutoff. | `(Flagged Defaults / Total Defaulted Loans) * 100` | Percentage (`0.0%`) | Target: Capture `> 60%` of defaults while flagging `< 20%` of volume |
