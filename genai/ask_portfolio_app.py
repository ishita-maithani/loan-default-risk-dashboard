
import os
import re
import json
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from google import genai
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

# Load .env from the main project folder
load_dotenv(BASE_DIR / ".env")

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)


# ============================================================
# 2. STREAMLIT PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Ask Your Portfolio — Retail Credit Risk Assistant",
    page_icon="🏦",
    layout="wide",
)


# ============================================================
# 3. DATABASE CONFIGURATION
# ============================================================

@st.cache_resource
def get_db_engine():
    """
    Create a PostgreSQL connection.
    URL.create safely handles special characters in passwords.
    """

    required_variables = [
        "DB_USER",
        "DB_PASSWORD",
    ]

    missing = [
        variable
        for variable in required_variables
        if not os.getenv(variable)
    ]

    if missing:
        raise ValueError(
            f"Missing database variables in .env: {', '.join(missing)}"
        )

    database_url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "loan_risk_db"),
    )

    return create_engine(
        database_url,
        pool_pre_ping=True,
        connect_args={
            "connect_timeout": 10,
        },
    )


# ============================================================
# 4. DATABASE SCHEMA CONTEXT
# ============================================================

SCHEMA_CONTEXT = """
You have read-only access to two PostgreSQL views
in database `loan_risk_db`.

VIEW 1: vw_loan_risk_scored
Contains 25,000 Indian retail loan records.

Available columns:

- loan_id (VARCHAR): Unique loan identifier
- issue_date (DATE): Loan origination date
- state (VARCHAR): Indian state name

- city_tier (VARCHAR): Exact stored values:
  'Tier-1 Metro'
  'Tier-2 Emerging'
  'Tier-3 Semi-Urban/Rural'

- loan_category (VARCHAR): Secured or Unsecured

- loan_type (VARCHAR):
  Personal Loan, Credit Card, Home Loan,
  Auto Loan, Education Loan, Business Loan

- loan_amount (NUMERIC): Principal amount in INR
- collateral_value (NUMERIC): Collateral value in INR
- ltv_ratio (NUMERIC): Loan-to-value percentage
- annual_income (NUMERIC): Borrower annual income
- net_monthly_income (NUMERIC): Monthly take-home income

- employment_type (VARCHAR): Exact stored values:
  'Salaried'
  'Self-Employed'
  'Business Owner'

- emp_length_years (NUMERIC): Years in current employment
- emp_history_band (VARCHAR): Employment history category
- income_bracket (VARCHAR): Income category
- cibil_score (INT): Credit bureau score (300 to 900)
- cibil_score_band (VARCHAR): <650, 650-699, 700-749, 750+
- foir_pct (NUMERIC): Fixed Obligation to Income Ratio
- foir_band (VARCHAR): FOIR category
- lti_ratio (NUMERIC): Loan-to-Income ratio
- interest_rate (NUMERIC): Annual interest rate
- tenure_months (INT): Loan duration in months

- dpd_status (VARCHAR):
  Current, SMA-0, SMA-1, SMA-2, or 90+ DPD (NPA)

- default_flag (INT):
  1 if 90+ DPD default, otherwise 0

- composite_risk_score (NUMERIC): Rule-based risk score
- risk_tier (VARCHAR): Low Risk, Medium Risk, High Risk
- risk_trigger_reasons (VARCHAR): Pipe-separated risk flags


VIEW 2: vw_segment_pareto

Available columns:

- risk_rank (INT)
- loan_type (VARCHAR)
- cibil_score_band (VARCHAR)
- foir_band (VARCHAR)
- total_loans (BIGINT)
- defaulted_loans (BIGINT)
- default_rate_pct (NUMERIC)
- ead_lakhs (NUMERIC)
- cumulative_ead_share_pct (NUMERIC)
"""


# ============================================================
# 5. SQL SECURITY GUARDRAILS
# ============================================================

FORBIDDEN_KEYWORDS = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|TRUNCATE|CREATE|"
    r"REPLACE|GRANT|REVOKE|COPY|EXECUTE|CALL|VACUUM|MERGE)\b",
    re.IGNORECASE,
)


def validate_read_only_sql(sql_query: str) -> str:
    """
    Clean Gemini output and enforce basic read-only SQL rules.
    """

    cleaned = re.sub(
        r"```(?:sql)?",
        "",
        sql_query,
        flags=re.IGNORECASE,
    ).strip()

    cleaned = cleaned.rstrip(";").strip()

    if not cleaned:
        raise ValueError("Gemini returned an empty SQL query.")

    if ";" in cleaned:
        raise ValueError(
            "Blocked: Multiple SQL statements are not permitted."
        )

    if not re.match(
        r"^(SELECT|WITH)\b",
        cleaned,
        flags=re.IGNORECASE,
    ):
        raise ValueError(
            "Blocked: Only SELECT or WITH queries are permitted."
        )

    if FORBIDDEN_KEYWORDS.search(cleaned):
        raise ValueError(
            "Blocked: Write, DDL, or administrative SQL detected."
        )

    if not re.search(
        r"\bLIMIT\b",
        cleaned,
        flags=re.IGNORECASE,
    ):
        cleaned += "\nLIMIT 100"

    return cleaned


# ============================================================
# 6. GEMINI CLIENT
# ============================================================

def get_gemini_client():
    """
    Initialize Gemini API client.
    """

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY not found in the .env file."
        )

    return genai.Client(api_key=api_key)


# ============================================================
# 7. CORRECT CITY-TIER FILTERS
# ============================================================

def correct_city_tier_filters(sql_query: str) -> str:
    """
    Correct incomplete city-tier filters generated by Gemini.

    Example:
    city_tier ILIKE 'Tier-2'

    becomes:
    city_tier ILIKE '%Tier-2%'

    This matches the actual database value:
    Tier-2 Emerging.
    """

    pattern = re.compile(
        r"""(\bcity_tier\s+(?:ILIKE|LIKE|=)\s*)
            (['"])(Tier-[123])\2""",
        re.IGNORECASE | re.VERBOSE,
    )

    corrected_sql = pattern.sub(
        lambda match: (
            f"{match.group(1)}"
            f"'%{match.group(3)}%'"
        ),
        sql_query,
    )

    return corrected_sql


# ============================================================
# 8. GENERATE SQL FROM USER QUESTION
# ============================================================

def generate_sql_from_question(client, user_question: str) -> str:
    """
    Translate natural-language questions into PostgreSQL SQL.
    """

    prompt = f"""
You are an expert PostgreSQL Data Analyst
for an Indian retail lending risk database.

Translate the user's question into one accurate,
read-only PostgreSQL SELECT query.

DATABASE SCHEMA:

{SCHEMA_CONTEXT}


MANDATORY CITY-TIER FILTER RULES:

The actual city_tier values in PostgreSQL are:

- Tier-1 Metro
- Tier-2 Emerging
- Tier-3 Semi-Urban/Rural

If the user asks for Tier-1 cities, use:

city_tier ILIKE '%Tier-1%'

If the user asks for Tier-2 cities, use:

city_tier ILIKE '%Tier-2%'

If the user asks for Tier-3 cities, use:

city_tier ILIKE '%Tier-3%'

NEVER use:

city_tier ILIKE 'Tier-2'

because it will not match the actual stored value
'Tier-2 Emerging'.

Apply the same wildcard rule to Tier-1 and Tier-3.


EMPLOYMENT FILTER RULES:

For self-employed applicants, use:

employment_type = 'Self-Employed'

For salaried applicants, use:

employment_type = 'Salaried'

For business owners, use:

employment_type = 'Business Owner'


DEFAULT RATE CALCULATION:

When the user asks for default rate, use:

ROUND(
    100.0 * SUM(default_flag)
    / NULLIF(COUNT(*), 0),
    2
) AS default_rate_pct

When appropriate, also include:

COUNT(*) AS total_loans

SUM(default_flag) AS defaulted_loans


OTHER SQL RULES:

1. Return ONLY raw PostgreSQL SQL.
2. Do not include explanations or markdown.
3. Generate only one SELECT query.
4. Use only columns in the supplied schema.
5. Use ILIKE for case-insensitive text matching.
6. Prefer aggregated metrics.
7. Use valid PostgreSQL syntax.
8. Never generate write or administrative operations.


FINANCIAL FORMATTING:

For large rupee sums in Crores:

ROUND(SUM(loan_amount) / 10000000.0, 2)

For rupee sums in Lakhs:

ROUND(SUM(loan_amount) / 100000.0, 2)


USER QUESTION:

{user_question}
"""

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
    )

    if not response.text:
        raise ValueError(
            "Gemini did not generate an SQL query."
        )

    generated_sql = response.text.strip()

    # Apply deterministic correction after Gemini generation.
    generated_sql = correct_city_tier_filters(
        generated_sql
    )

    return generated_sql


# ============================================================
# 9. EXECUTE READ-ONLY SQL QUERY
# ============================================================

def execute_read_only_query(
    engine,
    safe_sql: str,
) -> pd.DataFrame:
    """
    Execute SQL inside a PostgreSQL read-only transaction.
    """

    with engine.connect() as conn:

        try:
            conn.execute(
                text("SET TRANSACTION READ ONLY")
            )

            df = pd.read_sql(
                text(safe_sql),
                conn,
            )

            return df

        finally:
            conn.rollback()


# ============================================================
# 10. CHECK FOR ZERO MATCHING LOANS
# ============================================================

def has_zero_matching_loans(df: pd.DataFrame) -> bool:
    """
    Detect aggregate query results with zero matching loans.

    An aggregate query can return one row even when
    no records match its WHERE conditions.
    """

    if df.empty:
        return True

    if "total_loans" in df.columns:

        total = pd.to_numeric(
            df["total_loans"].iloc[0],
            errors="coerce",
        )

        if pd.notna(total) and total == 0:
            return True

    return False


# ============================================================
# 11. GENERATE EXECUTIVE TAKEAWAY
# ============================================================

def generate_two_sentence_takeaway(
    client,
    user_question: str,
    df: pd.DataFrame,
) -> str:
    """
    Generate a two-sentence business insight
    based only on actual query results.
    """

    preview_records = df.head(15).to_dict(
        orient="records"
    )

    prompt = f"""
You are a Senior Credit Risk Analyst
speaking to a Credit Manager.

Based strictly on the user's question and
the SQL result data, write an executive takeaway.

STRICT RULES:

1. Write EXACTLY 2 sentences.
2. Sentence 1 must directly answer the question.
3. Use exact figures from the result table.
4. Sentence 2 must explain the practical
   underwriting or portfolio risk implication.
5. Do not invent statistics or figures.
6. Do not claim that a segment has zero loans
   unless the result explicitly shows zero.
7. Do not mention SQL, JSON, or databases.
8. Do not confuse default count with default rate.

User Question:

{user_question}

Query Results:

{json.dumps(preview_records, default=str)}
"""

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
    )

    if not response.text:
        raise ValueError(
            "Gemini could not generate the executive takeaway."
        )

    return response.text.strip()


# ============================================================
# 12. STREAMLIT WEBSITE UI
# ============================================================

st.title(
    "🏦 Ask Your Portfolio — Credit Risk Assistant"
)

st.caption(
    "Natural-language Text-to-SQL interface over "
    "`loan_risk_db` (25,000 Indian retail loans) "
    "with read-only SQL guardrails."
)


# ============================================================
# 13. SIDEBAR - SAMPLE QUESTIONS
# ============================================================

with st.sidebar:

    st.header("Sample Credit Questions")

    sample_questions = [
        "Show me the default rate for self-employed applicants in Tier-2 cities with CIBIL under 700.",

        "Which 5 states have the highest Exposure at Default (₹ Cr) in Personal Loans?",

        "Compare default rate % and average FOIR across all loan types.",

        "How many applications have a composite risk score of 65 or higher, broken down by risk tier?",

        "Show the top 5 risk segments from vw_segment_pareto along with their cumulative EAD share.",
    ]

    selected_sample = st.radio(
        "Click a prompt to test:",
        sample_questions,
        index=0,
    )

    st.divider()

    st.info(
        "🔒 **Security Guardrail Active:** "
        "Only validated, read-only SELECT queries "
        "execute against PostgreSQL."
    )


# ============================================================
# 14. USER INPUT
# ============================================================

user_query = st.text_input(
    "Ask a question about your loan portfolio:",
    value=selected_sample,
)


# ============================================================
# 15. RUN PORTFOLIO ANALYSIS
# ============================================================

if st.button(
    "Run Portfolio Analysis",
    type="primary",
):

    if not user_query.strip():

        st.warning(
            "Please enter a question first."
        )

    else:

        try:

            # STEP 1: Initialize Gemini

            with st.spinner(
                "Connecting to Gemini AI..."
            ):

                client = get_gemini_client()


            # STEP 2: Connect to PostgreSQL

            with st.spinner(
                "Connecting to PostgreSQL..."
            ):

                engine = get_db_engine()

                with engine.connect() as conn:
                    conn.execute(
                        text("SELECT 1")
                    )


            # STEP 3: Generate SQL

            with st.spinner(
                "Translating question into PostgreSQL SQL..."
            ):

                raw_sql = generate_sql_from_question(
                    client,
                    user_query,
                )

                safe_sql = validate_read_only_sql(
                    raw_sql
                )


            # STEP 4: Execute SQL

            with st.spinner(
                "Executing read-only query against PostgreSQL..."
            ):

                result_df = execute_read_only_query(
                    engine,
                    safe_sql,
                )


            # STEP 5: Display generated SQL

            with st.expander(
                "Inspect Generated Read-Only SQL",
                expanded=False,
            ):

                st.code(
                    safe_sql,
                    language="sql",
                )


            # STEP 6: Handle empty results

            if has_zero_matching_loans(result_df):

                st.warning(
                    "The query executed successfully, "
                    "but no matching loans were found. "
                    "Please check the generated SQL filters."
                )

                st.subheader("Query Results")

                st.dataframe(
                    result_df,
                    use_container_width=True,
                )


            else:

                # STEP 7: Generate executive takeaway

                with st.spinner(
                    "Generating executive takeaway..."
                ):

                    takeaway = generate_two_sentence_takeaway(
                        client,
                        user_query,
                        result_df,
                    )


                # STEP 8: Display executive takeaway

                st.subheader(
                    "Executive Takeaway"
                )

                st.success(takeaway)


                # STEP 9: Display query results

                st.subheader(
                    "Query Results"
                )

                st.dataframe(
                    result_df,
                    use_container_width=True,
                )


                # STEP 10: Export results

                st.subheader(
                    "Export Results"
                )

                csv_bytes = result_df.to_csv(
                    index=False
                ).encode("utf-8")

                st.download_button(
                    label="Download CSV",
                    data=csv_bytes,
                    file_name="portfolio_query_result.csv",
                    mime="text/csv",
                )


        except ValueError as sec_err:

            st.error(
                f"SQL Guardrail / Configuration Error: {sec_err}"
            )


        except Exception as err:

            st.error(
                f"Execution Error: {type(err).__name__}: {err}"
            )
