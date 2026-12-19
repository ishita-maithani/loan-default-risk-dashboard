-- =============================================================================
-- FILE: sql/01_schema_and_load.sql
-- PURPOSE: Create retail_loans table schema, import loans_cleaned.csv, & verify
-- =============================================================================

DROP TABLE IF EXISTS retail_loans CASCADE;

CREATE TABLE retail_loans (
    loan_id                 VARCHAR(15) PRIMARY KEY,
    issue_date              DATE NOT NULL,
    state                   VARCHAR(50) NOT NULL,
    city_tier               VARCHAR(30) NOT NULL,
    loan_category           VARCHAR(20) NOT NULL,
    loan_type               VARCHAR(30) NOT NULL,
    employment_type         VARCHAR(30) NOT NULL,
    emp_length_years        NUMERIC(4,1) NOT NULL,
    emp_history_band        VARCHAR(20) NOT NULL,
    annual_income           NUMERIC(12,2) NOT NULL,
    net_monthly_income      NUMERIC(12,2) NOT NULL,
    income_bracket          VARCHAR(20) NOT NULL,
    cibil_score             INT NOT NULL,
    cibil_score_band        VARCHAR(20) NOT NULL,
    loan_amount             NUMERIC(12,2) NOT NULL,
    collateral_value        NUMERIC(12,2),          -- Nullable for Unsecured loans
    ltv_ratio               NUMERIC(6,2),           -- Nullable for Unsecured loans
    tenure_months           INT NOT NULL,
    interest_rate           NUMERIC(5,2) NOT NULL,
    existing_monthly_emis   NUMERIC(12,2) NOT NULL,
    proposed_emi            NUMERIC(12,2) NOT NULL,
    foir_pct                NUMERIC(5,2) NOT NULL,
    foir_band               VARCHAR(25) NOT NULL,
    lti_ratio               NUMERIC(6,2) NOT NULL,
    high_foir_outlier_flag  SMALLINT NOT NULL,
    dpd_status              VARCHAR(25) NOT NULL,
    default_flag            SMALLINT NOT NULL CHECK (default_flag IN (0, 1))
);

-- Create indexes on high-cardinality filter columns for fast Power BI & SQL queries
CREATE INDEX idx_loans_category ON retail_loans(loan_category);
CREATE INDEX idx_loans_cibil_band ON retail_loans(cibil_score_band);
CREATE INDEX idx_loans_state ON retail_loans(state);
CREATE INDEX idx_loans_default ON retail_loans(default_flag);