-- =============================================================================
-- FILE: sql/02_eda_queries.sql
-- PURPOSE: Exploratory Data Analysis aligned with Stage 1 KPI Dictionary
-- =============================================================================

-- 1. EXECUTIVE PORTFOLIO HEALTH KPIs
SELECT 
    COUNT(loan_id) AS total_applications,
    ROUND(SUM(loan_amount) / 10000000.0, 2) AS total_disbursed_cr,
    SUM(default_flag) AS defaulted_loans,
    ROUND(AVG(default_flag) * 100, 2) AS default_rate_pct,
    ROUND(SUM(CASE WHEN default_flag = 1 THEN loan_amount ELSE 0 END) / 10000000.0, 2) AS exposure_at_default_cr,
    ROUND(AVG(foir_pct), 2) AS avg_foir_pct,
    ROUND(AVG(cibil_score), 0) AS avg_cibil_score
FROM retail_loans;

-- 2. DEFAULT ANALYSIS BY LOAN CATEGORY & PRODUCT TYPE
SELECT 
    loan_category,
    loan_type,
    COUNT(loan_id) AS total_loans,
    ROUND(SUM(loan_amount) / 10000000.0, 2) AS disbursed_cr,
    SUM(default_flag) AS defaulted_loans,
    ROUND(AVG(default_flag) * 100, 2) AS default_rate_pct,
    ROUND(SUM(CASE WHEN default_flag = 1 THEN loan_amount ELSE 0 END) / 10000000.0, 2) AS ead_cr
FROM retail_loans
GROUP BY loan_category, loan_type
ORDER BY default_rate_pct DESC;

-- 3. DEFAULT ANALYSIS BY INCOME BRACKET & LTI RATIO
SELECT 
    income_bracket,
    COUNT(loan_id) AS total_loans,
    ROUND(AVG(lti_ratio), 2) AS avg_lti_ratio,
    ROUND(AVG(foir_pct), 2) AS avg_foir_pct,
    ROUND(AVG(default_flag) * 100, 2) AS default_rate_pct,
    ROUND(SUM(CASE WHEN default_flag = 1 THEN loan_amount ELSE 0 END) / 10000000.0, 2) AS ead_cr
FROM retail_loans
GROUP BY income_bracket
ORDER BY default_rate_pct DESC;

-- 4. DEFAULT ANALYSIS BY EMPLOYMENT TYPE & TENURE BAND
SELECT 
    employment_type,
    emp_history_band,
    COUNT(loan_id) AS total_loans,
    ROUND(AVG(default_flag) * 100, 2) AS default_rate_pct,
    ROUND(SUM(CASE WHEN default_flag = 1 THEN loan_amount ELSE 0 END) / 10000000.0, 2) AS ead_cr
FROM retail_loans
GROUP BY employment_type, emp_history_band
ORDER BY default_rate_pct DESC;

-- 5. GEOGRAPHIC RISK CONCENTRATION (STATE & CITY TIER)
SELECT 
    city_tier,
    state,
    COUNT(loan_id) AS total_loans,
    ROUND(AVG(default_flag) * 100, 2) AS default_rate_pct,
    ROUND(SUM(CASE WHEN default_flag = 1 THEN loan_amount ELSE 0 END) / 10000000.0, 2) AS ead_cr
FROM retail_loans
GROUP BY city_tier, state
ORDER BY ead_cr DESC
LIMIT 15;

-- 6. CIBIL BAND x FOIR BAND RISK MATRIX (CORE UNDERWRITING DRIVERS)
SELECT 
    cibil_score_band,
    foir_band,
    COUNT(loan_id) AS total_loans,
    ROUND(AVG(default_flag) * 100, 2) AS default_rate_pct,
    ROUND(SUM(CASE WHEN default_flag = 1 THEN loan_amount ELSE 0 END) / 10000000.0, 2) AS ead_cr
FROM retail_loans
GROUP BY cibil_score_band, foir_band
ORDER BY cibil_score_band, foir_band;