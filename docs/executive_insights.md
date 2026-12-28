# Executive Insights & Business Recommendations
## Retail Loan Default Risk Analytics & Underwriting Decision System

### 1. Project Overview

This project analyses 25,000 synthetic Indian retail loan records to understand borrower default patterns, identify high-risk customer segments, and evaluate portfolio exposure.

The analysis was performed using PostgreSQL and SQL, with the objective of supporting data-driven credit risk monitoring and underwriting decisions.

The following findings were identified through portfolio-level analysis, risk-score threshold evaluation, borrower segmentation, Pareto analysis, and employment tenure analysis.

---

### 2. Overall Portfolio Performance

**Key Metrics**

| Metric | Result |
|---|---:|
| Total loans analysed | 25,000 |
| Total loan disbursals | ₹2,727.83 Crore |
| Total defaults | 1,492 |
| Portfolio default rate | 5.97% |
| Default-associated loan exposure (EAD proxy) | ₹168.23 Crore |

**Finding:**

The analysis covered 25,000 loan records representing ₹2,727.83 crore in total loan disbursals. The portfolio recorded 1,492 defaults, resulting in an overall default rate of 5.97% and ₹168.23 crore in default-associated loan exposure.

**Business Recommendation:**

Monitor portfolio default trends, loan performance, and exposure across borrower segments to identify emerging credit risks and support informed lending decisions.

---

### 3. Finding 1: Risk Score Threshold Analysis – Manual Review Gate

**Key Metrics**

| Metric | Result |
|---|---:|
| Risk-score threshold | 65 |
| Applications flagged | 3,345 |
| Flagged application volume | 13.38% |
| Total recorded defaults | 1,492 |
| Defaults captured | 700 |
| Default capture rate | 46.92% |
| Default-associated exposure captured | ₹75.08 Crore |

**Finding:**

At a composite risk-score threshold of 65, the system flags 3,345 applications, representing 13.38% of the total portfolio. These flagged applications account for 700 of the 1,492 recorded defaults, capturing 46.92% of all defaults by count and ₹75.08 crore in default-associated loan exposure.

**Business Recommendation:**

Introduce a proposed manual underwriting review for applications with a composite risk score of 65 or above. This threshold can help prioritise higher-risk applications for additional assessment while keeping the review workload focused.

**Business Impact:**

The selected threshold identifies nearly 47% of recorded defaults while flagging approximately 13% of applications. This provides a measurable starting point for balancing credit risk identification with underwriting workload.

---

### 4. Finding 2: High-Risk Unsecured Borrower Segment

**Segment Conditions:**

- Loan category: Unsecured
- FOIR: Above 55%
- CIBIL score: Below 680

**Key Metric**

| Metric | Result |
|---|---:|
| Segment default rate | 33.73% |
| Overall portfolio default rate | 5.97% |
| Segment default rate relative to portfolio | Approximately 5.65 times |

**Finding:**

Unsecured borrowers with a FOIR above 55% and a CIBIL score below 680 recorded a default rate of 33.73%. This is approximately 5.65 times the overall portfolio default rate of 5.97%, indicating a substantial concentration of default risk within this borrower segment.

**Business Recommendation:**

Apply enhanced affordability assessments to unsecured applicants with high FOIR and lower CIBIL scores. Consider additional income verification, stricter loan eligibility checks, and more detailed repayment-capacity assessments before approval.

**Business Impact:**

Targeted underwriting checks can help credit teams focus their assessment efforts on a borrower segment with a considerably higher observed default rate rather than applying identical restrictions across the entire portfolio.

---

### 5. Finding 3: Pareto Analysis – Concentration of Credit Exposure

**Key Metrics**

| Metric | Result |
|---|---:|
| Total borrower segments | 60 |
| Segments required to reach 80% EAD | 12 |
| Cumulative EAD contribution | 80.15% |
| Share of total segments | 20% |

**Finding:**

Pareto analysis revealed that 12 out of 60 borrower segments, representing just 20% of the total segments, account for 80.15% of the portfolio's total Exposure at Default (EAD). This indicates that credit exposure is concentrated within a relatively small number of borrower segments.

**Business Recommendation:**

Prioritise these 12 high-exposure segments for enhanced credit monitoring, early-warning assessments, and targeted collection strategies. Credit teams can focus their resources on borrower segments contributing the largest share of portfolio exposure.

**Business Impact:**

The analysis helps identify the borrower segments contributing most significantly to portfolio exposure, enabling more focused risk monitoring and better allocation of credit management resources.

---

### 6. Finding 4: Employment Tenure Analysis

**Key Metrics**

| Employment Tenure | Total Loans | Total Defaults | Default Rate |
|---|---:|---:|---:|
| Below 2 Years | 9,844 | 742 | 7.54% |
| 2–5 Years | 9,016 | 461 | 5.11% |
| 6+ Years | 6,140 | 289 | 4.71% |
| **Total** | **25,000** | **1,492** | **5.97%** |

**Finding:**

Employment tenure analysis revealed differences in default rates across borrower groups.

Borrowers with less than two years of employment recorded the highest default rate of 7.54%, with 742 defaults among 9,844 loans.

The default rate declined to 5.11% for borrowers with 2–5 years of employment and further decreased to 4.71% for borrowers with six or more years of employment.

The below-two-year employment group had approximately 1.60 times the default rate of the six-plus-year group.

**Business Recommendation:**

Consider enhanced income verification and employment stability assessments for borrowers with shorter employment histories. Evaluate employment tenure alongside CIBIL scores, FOIR, and other affordability indicators rather than using it as a standalone rejection criterion.

**Business Impact:**

This analysis identifies employment tenure as a useful borrower segmentation factor for credit risk monitoring and supports more informed underwriting assessments.

---

### 7. Consolidated Business Recommendations

Based on the findings, the following actions are proposed:

1. **Risk-Based Manual Review:** Prioritise applications with composite risk scores of 65 or above for additional underwriting review.

2. **Enhanced Unsecured Loan Assessment:** Apply additional affordability and income verification checks to unsecured borrowers with high FOIR and lower CIBIL scores.

3. **Exposure-Based Monitoring:** Focus monitoring efforts on the 12 borrower segments contributing 80.15% of total EAD.

4. **Employment Stability Assessment:** Include employment tenure as one of the factors in borrower affordability and creditworthiness assessments.

5. **Continuous Portfolio Monitoring:** Regularly track portfolio default rates, default-associated exposure, risk-score performance, and borrower-segment trends.

---

### 8. Conclusion

The analysis demonstrates how SQL-based portfolio analysis and borrower segmentation can support credit risk monitoring and underwriting decisions.

The findings highlight the importance of risk-score-based application prioritisation, identifying high-risk unsecured borrowers, understanding exposure concentration, and evaluating employment stability.

By translating portfolio data into measurable findings and actionable recommendations, this project demonstrates how data analytics can support more informed lending and credit risk management decisions.

---

### 9. Important Project Limitations

- The dataset consists of synthetic loan records and does not represent actual bank customer data.
- Default-associated exposure is approximated using the original loan amount for defaulted records, rather than a separately calculated outstanding balance.
- Risk-score threshold analysis identifies recorded defaults above the selected cutoff; it does not prove that these defaults could have been prevented.
- Observed relationships between borrower characteristics and defaults do not establish causation.
- The proposed underwriting recommendations require validation against actual lending outcomes and business policies before implementation.