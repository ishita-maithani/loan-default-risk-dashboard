# Stage 1: Business Problem & Scope — Loan Default Risk Analysis

**Domain:** Banking, Financial Services & Insurance (BFSI) — Retail Lending  
**Tools:** Python, PostgreSQL / MySQL, Power BI, GitHub  

---

## 1. Business Context & Pain Point
A retail lending institution is experiencing rising credit losses driven by Non-Performing Assets (NPAs), particularly across its unsecured retail loan book. Currently, incoming loan applications are screened using fragmented rules without a unified risk-scoring mechanism. As a result, credit officers spend manual review bandwidth on low-risk applications while high-risk borrowers slip through, increasing capital write-offs and provisioning costs.

---

## 2. Core Business Question
> **Which customer segments have the highest loan default probability, and which incoming applications should the credit team flag for manual review?**

---

## 3. Project Objectives
1. **Quantify Portfolio Health:** Measure total loan volume, total disbursed value (in ₹ Lakhs/Crores), overall default rate (%), and total Exposure at Default (EAD).
2. **Isolate High-Risk Segments:** Evaluate default concentration across four core dimensions—**income bracket, loan type, employment history, and geography (state & city tier)**.
3. **Design a Rule-Based Risk Score:** Build a transparent **Composite Risk Score (0–100)** in SQL combining credit bureau score (CIBIL), repayment burden (FOIR), loan product type, and job stability.
4. **Enable Threshold Simulation:** Provide an interactive Power BI What-If cutoff simulator so underwriting managers can balance manual review workload against potential default losses prevented.

---

## 4. Analytical Scope & Dimensions
* **Loan Types:** Unsecured (Personal Loan, Consumer Durable) vs. Secured (Home Loan, Auto Loan, Loan Against Property).
* **Customer Demographics & Financials:** Annual income bracket, employment type (Salaried, Self-Employed, Business Owner), employment tenure (years), CIBIL score band, and Fixed Obligation to Income Ratio (FOIR).
* **Geographic Granularity:** Indian States and City Tiers (Tier-1 Metro, Tier-2 Emerging, Tier-3 Semi-Urban/Rural).
* **Target Outcome:** Binary `default_flag` (`1` = Defaulted / 90+ Days Past Due, `0` = Performing / Standard).

---

## 5. Target Audience & Decision Matrix

| Stakeholder | Role | Primary Focus | Decision Supported |
| :--- | :--- | :--- | :--- |
| **VP / Head of Credit Risk** | Executive Leadership | Portfolio default rate %, ₹ Exposure at Default, monthly delinquency trends, regional concentration. | Tightens credit policy, adjusts risk-based pricing, or caps exposure in high-default regions. |
| **Credit Underwriting Manager** | Operations Lead | Default drivers (FOIR, CIBIL, loan type) and operational review capacity. | Sets the automated approval vs. manual review cutoff score. |
| **Credit Risk Officer** | Frontline Underwriter | Flagged high-risk applications and specific risk triggers (e.g., FOIR > 55% + CIBIL < 680). | Approves, rejects, or requests additional income/collateral verification. |

---

## 6. BFSI Domain & Regulatory Guardrails (Indian Context)
* **NPA & Delinquency Definition:** Aligned with RBI prudential norms where accounts overdue for **more than 90 days (90+ DPD)** are classified as Non-Performing Assets (Defaults), preceded by Special Mention Account buckets (`SMA-0`: 1–30 DPD, `SMA-1`: 31–60 DPD, `SMA-2`: 61–90 DPD).
* **Credit Bureau Benchmarks (CIBIL 300–900):** `750+` represents Prime borrowers (low risk); `700–749` represents Moderate risk; `< 680` indicates elevated repayment risk.
* **Repayment Capacity (FOIR):** Indian retail lenders generally cap Fixed Obligation to Income Ratio at **50%–55%** for salaried applicants; obligations exceeding this threshold sharply increase default probability.
* **Collateral Impact:** Secured loans carry lower Loss Given Default (LGD) due to underlying collateral, whereas unsecured personal loans carry higher default sensitivity and loss severity.
