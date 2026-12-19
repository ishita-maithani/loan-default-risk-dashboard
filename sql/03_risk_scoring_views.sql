-- =============================================================================
-- FILE: sql/03_risk_scoring_views.sql
-- PURPOSE: Composite Risk Score (0-100), Pareto Window Analysis & Power BI Views
-- =============================================================================

-- 1. MASTER VIEW WITH COMPOSITE RISK SCORE (0-100) & REASON TAGS
CREATE OR REPLACE VIEW vw_loan_risk_scored AS
WITH scored_base AS (
    SELECT 
        r.*,
        -- Component 1: CIBIL Score Weight (Max 40 pts)
        CASE 
            WHEN r.cibil_score < 650 THEN 40
            WHEN r.cibil_score BETWEEN 650 AND 699 THEN 25
            WHEN r.cibil_score BETWEEN 700 AND 749 THEN 10
            ELSE 0
        END AS pts_cibil,
        
        -- Component 2: FOIR Affordability Weight (Max 30 pts)
        CASE 
            WHEN r.foir_pct > 55 THEN 30
            WHEN r.foir_pct BETWEEN 41 AND 55 THEN 15
            ELSE 0
        END AS pts_foir,
        
        -- Component 3: Product Collateral Weight (Max 15 pts)
        CASE 
            WHEN r.loan_category = 'Unsecured' THEN 15
            ELSE 0
        END AS pts_product,
        
        -- Component 4: Employment Stability Weight (Max 15 pts)
        CASE 
            WHEN r.emp_history_band IN ('< 2 Years', 'Unknown') THEN 15
            WHEN r.emp_history_band = '2–5 Years' THEN 7
            ELSE 0
        END AS pts_employment
    FROM retail_loans r
)
SELECT 
    s.*,
    (s.pts_cibil + s.pts_foir + s.pts_product + s.pts_employment) AS composite_risk_score,
    CASE 
        WHEN (s.pts_cibil + s.pts_foir + s.pts_product + s.pts_employment) >= 65 THEN 'High Risk (Manual Review)'
        WHEN (s.pts_cibil + s.pts_foir + s.pts_product + s.pts_employment) >= 36 THEN 'Medium Risk'
        ELSE 'Low Risk'
    END AS risk_tier,
    COALESCE(
        NULLIF(
            CONCAT_WS(' | ',
                CASE WHEN s.cibil_score < 680 THEN 'Low CIBIL (<680)' END,
                CASE WHEN s.foir_pct > 55 THEN 'High FOIR (>55%)' END,
                CASE WHEN s.loan_category = 'Unsecured' THEN 'Unsecured Loan' END,
                CASE WHEN s.emp_history_band IN ('< 2 Years', 'Unknown') THEN 'Unstable/Unknown Tenure' END
            ),
            ''
        ),
        'No Major Red Flags'
    ) AS risk_trigger_reasons
FROM scored_base s;

-- 2. PARETO SEGMENT RANKING VIEW USING CTEs & WINDOW FUNCTIONS
CREATE OR REPLACE VIEW vw_segment_pareto AS
WITH segment_ead AS (
    SELECT 
        loan_type,
        cibil_score_band,
        foir_band,
        COUNT(loan_id) AS total_loans,
        SUM(default_flag) AS defaulted_loans,
        ROUND(AVG(default_flag) * 100, 2) AS default_rate_pct,
        ROUND(SUM(CASE WHEN default_flag = 1 THEN loan_amount ELSE 0 END) / 100000.0, 2) AS ead_lakhs
    FROM vw_loan_risk_scored
    GROUP BY loan_type, cibil_score_band, foir_band
)
SELECT 
    RANK() OVER (ORDER BY ead_lakhs DESC) AS risk_rank,
    loan_type,
    cibil_score_band,
    foir_band,
    total_loans,
    defaulted_loans,
    default_rate_pct,
    ead_lakhs,
    ROUND(
        SUM(ead_lakhs) OVER (ORDER BY ead_lakhs DESC) * 100.0 / 
        NULLIF(SUM(ead_lakhs) OVER (), 0),
        2
    ) AS cumulative_ead_share_pct
FROM segment_ead;

-- 3. VALIDATE RISK TIER SEPARATION & CAPTURE RATE AT CUTOFF >= 65
SELECT 
    risk_tier,
    COUNT(loan_id) AS applications,
    ROUND(COUNT(loan_id) * 100.0 / SUM(COUNT(loan_id)) OVER (), 2) AS volume_share_pct,
    SUM(default_flag) AS defaults_caught,
    ROUND(AVG(default_flag) * 100, 2) AS tier_default_rate_pct,
    ROUND(SUM(default_flag) * 100.0 / SUM(SUM(default_flag)) OVER (), 2) AS default_capture_rate_pct
FROM vw_loan_risk_scored
GROUP BY risk_tier
ORDER BY tier_default_rate_pct DESC;