# Loan Default Risk Analytics Dashboard

An end-to-end credit risk analytics project analysing a simulated Indian retail lending portfolio of 25,000 loans using Python, PostgreSQL, SQL, Power BI and Generative AI.

The project transforms raw loan data into actionable portfolio insights, identifies high-risk borrower segments, evaluates risk-screening thresholds and provides interactive reporting tools for credit risk and underwriting teams.

---

## 1. Business Problem

Retail lending institutions face a continuous challenge: approving creditworthy borrowers while controlling potential loan defaults.

Traditional approval rules can either allow high-risk applications to pass through or unnecessarily reject borrowers who may be creditworthy.

This project addresses three important business questions:

1. **Portfolio Health:** What is the overall portfolio default rate and Exposure at Default (EAD)?
2. **Risk Concentration:** Which borrower segments contribute most to portfolio risk and EAD?
3. **Operational Threshold:** How effectively can a risk-score threshold identify defaulted loans while controlling the number of applications requiring additional review?

The analysis is designed around the needs of credit risk analysts and underwriting teams.

---

## 2. Project Objectives

- Analyse 25,000 retail loan records.
- Clean and prepare raw loan data using Python.
- Store and analyse loan records using PostgreSQL.
- Perform exploratory data analysis using SQL.
- Develop borrower risk scores and risk-segmentation views.
- Identify important risk drivers, including CIBIL score, FOIR, employment stability and city tier.
- Perform Pareto analysis to understand EAD concentration.
- Build an interactive Power BI dashboard.
- Evaluate a composite risk-score screening threshold.
- Integrate Gemini-powered executive reporting and natural-language SQL exploration.

---

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data generation, cleaning and preparation |
| Pandas & NumPy | Data manipulation and numerical operations |
| PostgreSQL | Database storage and management |
| SQL | EDA, aggregations, risk scoring and segmentation |
| Power BI | Interactive dashboard and risk analysis |
| DAX | Measures, KPIs and What-If analysis |
| Streamlit | Interactive portfolio question-answering application |
| Gemini API | AI-generated insights and natural-language SQL |
| Git & GitHub | Version control and project documentation |

---

## 4. End-to-End Project Architecture

```mermaid
flowchart TD
    A[Python Data Generation and Cleaning] --> B[25,000 Retail Loan Records]
    B --> C[PostgreSQL Database]
    C --> D[SQL EDA and Risk Scoring]
    D --> E[Risk Segmentation and Pareto Analysis]
    E --> F[Power BI Dashboard]
    E --> G[GenAI Executive Risk Memo]
    E --> H[Streamlit Text-to-SQL Application]
```

### Project Workflow

1. Generated and cleaned the retail loan dataset using Python.
2. Loaded structured loan records into PostgreSQL.
3. Performed SQL-based exploratory data analysis.
4. Created risk-scoring logic and analytical views.
5. Analysed default patterns and EAD concentration across borrower segments.
6. Built Power BI dashboards for portfolio monitoring.
7. Integrated Gemini for automated risk reporting and natural-language portfolio exploration.

---

## 5. Key Portfolio Findings

The following findings were obtained from the project's SQL analysis.

### 5.1 Overall Portfolio Performance

| Metric | Result |
|---|---:|
| Total loans analysed | 25,000 |
| Total disbursed amount | ₹2,727.83 Crore |
| Total defaults | 1,492 |
| Portfolio default rate | 5.97% |
| Total Exposure at Default (EAD) | ₹168.23 Crore |

**Business Insight:**

The portfolio contains 25,000 loans with a default rate of 5.97%. The associated Exposure at Default is ₹168.23 crore. These baseline indicators provide a starting point for monitoring portfolio quality and identifying areas requiring closer credit-risk assessment.

### 5.2 Risk Screening Threshold Analysis

The composite risk-score screening analysis evaluated a threshold of 65.

| Metric | Result |
|---|---:|
| Applications flagged for review | 3,345 |
| Percentage of total applications flagged | 13.38% |
| Defaulted loans identified | 700 |
| Default capture rate | 46.92% |
| EAD associated with captured defaults | ₹75.08 Crore |

**Business Insight:**

At the selected threshold of 65, the screening process flags 13.38% of applications for additional review and identifies 700 of the 1,492 defaulted loans.

This represents a default capture rate of 46.92%, with ₹75.08 crore of EAD associated with the captured defaults.

The result illustrates the potential of risk-based screening to prioritise underwriting attention rather than applying the same level of manual review to every application.

### 5.3 Pareto Analysis – EAD Concentration

| Metric | Result |
|---|---:|
| Number of segments required to reach 80% EAD | 12 |
| Cumulative EAD share at the 12th segment | 80.15% |

**Business Insight:**

The Pareto analysis indicates that 12 borrower segments account for 80.15% of cumulative Exposure at Default.

This highlights the concentration of portfolio exposure across specific borrower segments and supports prioritising those segments for further investigation and monitoring.

### 5.4 Employment Stability Analysis

| Employment Tenure | Total Loans | Total Defaults | Default Rate |
|---|---:|---:|---:|
| Below 2 Years | 9,844 | 742 | 7.54% |
| 2–5 Years | 9,016 | 461 | 5.11% |
| 6+ Years | 6,140 | 289 | 4.71% |

**Business Insight:**

Borrowers with employment tenure below two years have the highest observed default rate among the three employment-tenure groups.

The default rate decreases across the longer-tenure groups, suggesting that employment stability is an important variable to investigate during borrower risk assessment.

### 5.5 Unsecured Lending Stress Analysis

| Metric | Result |
|---|---:|
| Unsecured stress default rate | 33.73% |

**Business Insight:**

The unsecured stress analysis recorded a default rate of 33.73% within the analysed stress scenario.

This indicates the importance of monitoring unsecured lending exposure and assessing borrower repayment capacity carefully.

*Note: This is a scenario-specific result and should not be interpreted as the default rate of the entire unsecured loan portfolio.*

---

## 6. Power BI Dashboard

The Power BI dashboard provides an interactive view of portfolio performance, borrower risk drivers and applications requiring additional credit review.

### Dashboard Pages

**Page 1 – Executive Risk Overview**

Provides a high-level view of portfolio KPIs, default performance and overall exposure.

**Page 2 – Segment Driver Deep Dive**

Explores borrower segments and risk patterns across CIBIL score, FOIR, employment stability, loan products and city tiers.

**Page 3 – Credit Team Action Queue**

Helps prioritise applications based on their composite risk scores and associated risk indicators.

### Dashboard Screenshots

The dashboard screenshots are available in:

`powerbi/screenshots/`

Power BI report:

`powerbi/loan_default_risk_dashboard.pbix`

---

## 7. GenAI Integration

Generative AI was integrated to extend the project beyond traditional dashboard reporting.

### 7.1 Automated Executive Risk Memo

A Python application connects to PostgreSQL, extracts portfolio-level risk metrics and uses the Gemini API to generate an executive credit-risk memo.

**Output files:**

- `docs/monthly_credit_risk_memo.md`
- `docs/monthly_credit_risk_memo.pdf`

### 7.2 Ask Your Portfolio – Natural Language to SQL

A Streamlit application allows users to ask questions about the retail loan portfolio using natural language.

The application:

1. Accepts a portfolio-related question.
2. Uses Gemini to generate a SQL query.
3. Applies read-only SQL checks.
4. Executes the query against PostgreSQL.
5. Displays the results in an interactive table.
6. Generates an executive takeaway based on the query results.
7. Supports CSV export.

The application is designed for read-only analytical exploration.

**Application file:** `genai/ask_portfolio_app.py`

**Screenshot evidence:** `genai/screenshots/`

---

## 8. Project Folder Structure

```text
loan-default-risk-dashboard/
│
├── data/
│   ├── raw/
│   │   └── loans_raw.csv
│   └── processed/
│       └── loans_cleaned.csv
│
├── scripts/
│   └── 01_data_cleaning.py
│
├── sql/
│   ├── 01_schema_and_load.sql
│   ├── 02_eda_queries.sql
│   └── 03_risk_scoring_views.sql
│
├── powerbi/
│   ├── loan_default_risk_dashboard.pbix
│   └── screenshots/
│
├── genai/
│   ├── screenshots/
│   ├── ask_portfolio_app.py
│   ├── generate_risk_memo.py
│   └── requirements.txt
│
├── docs/
│   ├── 01_business_problem_and_scope.md
│   ├── 02_kpi_dictionary.md
│   ├── executive_insights.md
│   ├── monthly_credit_risk_memo.md
│   └── monthly_credit_risk_memo.pdf
│
├── .gitignore
└── README.md
```

---

## 9. How to Run the Project

### Prerequisites

- Python 3.11
- PostgreSQL
- Power BI Desktop
- Git
- Gemini API key (for GenAI applications)

### Step 1 – Clone the Repository

```bash
git clone https://github.com/ishita-maithani/loan-default-risk-dashboard.git
cd loan-default-risk-dashboard
```

### Step 2 – Install Python Dependencies

```bash
pip install pandas numpy sqlalchemy psycopg2-binary python-dotenv google-genai streamlit
```

For the GenAI applications, install the requirements file:

```bash
pip install -r genai/requirements.txt
```

### Step 3 – Configure Environment Variables

Create a local `.env` file in the project root.

Add your own PostgreSQL and Gemini configuration:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=loan_risk_db
DB_USER=your_postgres_username
DB_PASSWORD=your_postgres_password

GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_available_gemini_model
```

Use your actual local database credentials and the Gemini model supported by your API account.

**Never upload `.env` or expose API keys and database passwords on GitHub.**

### Step 4 – Prepare the Database

Create the PostgreSQL database and execute the SQL scripts in the following order:

1. `sql/01_schema_and_load.sql`
2. `sql/02_eda_queries.sql`
3. `sql/03_risk_scoring_views.sql`

Ensure the required tables and analytical views are created before running the GenAI applications.

### Step 5 – Run the GenAI Risk Memo Generator

```bash
python genai/generate_risk_memo.py
```

The application generates the executive risk memo in Markdown and PDF formats.

### Step 6 – Run the Streamlit Application

```bash
streamlit run genai/ask_portfolio_app.py
```

Open the local URL displayed in the terminal to interact with the application.

### Step 7 – Explore the Power BI Dashboard

Open:

`powerbi/loan_default_risk_dashboard.pbix`

Connect or refresh the data source using your local setup if required.

---

## 10. Business Recommendations

Based on the observed portfolio findings, the following areas deserve further investigation:

1. **Prioritise high-exposure segments:** Use the Pareto findings to focus portfolio monitoring on the segments contributing the largest share of EAD.
2. **Review employment stability:** Examine additional income-verification requirements for borrowers with shorter employment tenure.
3. **Evaluate risk thresholds:** Compare alternative composite risk-score cutoffs to understand the trade-off between default capture and manual review workload.
4. **Monitor unsecured lending:** Conduct closer monitoring of repayment capacity and risk exposure in unsecured lending stress scenarios.
5. **Strengthen portfolio reporting:** Use automated reporting and interactive SQL exploration to make portfolio insights more accessible to credit and underwriting teams.

These recommendations are analytical suggestions based on the simulated dataset, not validated lending policies.

---

## 11. Limitations and Assumptions

- The project uses a simulated retail loan dataset designed for analytical and portfolio demonstration purposes.
- The findings do not represent the actual performance of any bank or financial institution.
- Risk-score thresholds are analytical screening scenarios and require validation before real-world use.
- The observed associations between borrower characteristics and defaults do not establish causation.
- GenAI-generated summaries and SQL queries should be reviewed before being used for business decisions.
- The application is a portfolio demonstration, not a production-grade credit underwriting system.

---

## 12. Key Skills Demonstrated

**Data Analytics:** Data cleaning, exploratory data analysis, KPI development, segmentation and business insights.

**SQL & Database Management:** PostgreSQL, joins, aggregations, CTEs, window functions, analytical views and risk scoring.

**Business Intelligence:** Power BI, DAX, dashboard development, KPI reporting and What-If analysis.

**Python:** Pandas, NumPy, SQLAlchemy and application development.

**Generative AI:** Gemini API integration, automated reporting and natural-language-to-SQL exploration.

**Version Control:** Git and GitHub.

---

## 13. Project Repository

**GitHub:** https://github.com/ishita-maithani/loan-default-risk-dashboard

---

*Developed as an end-to-end credit risk analytics portfolio project using Python, PostgreSQL, SQL, Power BI and Generative AI.*