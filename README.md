# Retail Loan Default Risk Analytics & Underwriting Decision System

End-to-end credit risk analytics pipeline across **25,000 Indian retail loan records**, combining **Python** data engineering, **PostgreSQL** risk scoring & Pareto window views, a **3-page Star Schema Power BI dashboard** with an interactive What-If cutoff simulator, and **Gemini API** automation for executive risk memos and read-only Text-to-SQL querying.

---

## 1. Business Problem
Retail lending portfolios face silent margin erosion when high-risk loan applications slip through static approval rules, while overly strict blanket cutoffs reject creditworthy borrowers. This project answers three core questions for a **VP of Credit Risk** and **Underwriting Operations Team**:
1. **Portfolio Health:** What is our baseline **90+ DPD (NPA) default rate** and **Exposure at Default (EAD in ₹ Crores)** across products, income tiers, and Indian states?
2. **Root-Cause Drivers:** Which borrower segments (CIBIL band, FOIR burden, employment stability, city tier) concentrate ~80% of total default losses?
3. **Operational Threshold:** What composite risk score cutoff balances manual underwriting workload against maximum default loss capture?

---

## 2. End-to-End Architecture

```mermaid
flowchart LR
    A[Python ETL & Cleaning<br/>25,000 Retail Loans] --> B[(PostgreSQL: loan_risk_db<br/>retail_loans + Indexes)]
    B --> C[SQL Scoring & Views<br/>vw_loan_risk_scored<br/>vw_segment_pareto]
    C --> D[Power BI Star Schema<br/>fact_loans + 4 Dimensions<br/>DAX What-If Simulator]
    C --> E[GenAI Risk Brief<br/>Anonymized JSON -> PDF]
    C --> F[Streamlit Text-to-SQL<br/>Read-Only SELECT Guardrails]