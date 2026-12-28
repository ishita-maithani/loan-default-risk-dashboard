
import json
import os
from datetime import datetime
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from fpdf import FPDF
from google import genai
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.exc import SQLAlchemyError


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from project root
load_dotenv(BASE_DIR / ".env")

# Output directory
OUTPUT_DIR = BASE_DIR / "docs"

MD_OUTPUT_PATH = OUTPUT_DIR / "monthly_credit_risk_memo.md"
PDF_OUTPUT_PATH = OUTPUT_DIR / "monthly_credit_risk_memo.pdf"

# Gemini model (can also be changed through .env)
GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)


# ============================================================
# 2. POSTGRESQL DATABASE CONNECTION
# ============================================================

def create_database_engine():
    """Create a safe PostgreSQL connection."""

    required_variables = ["DB_USER", "DB_PASSWORD"]

    missing = [
        variable for variable in required_variables
        if not os.getenv(variable)
    ]

    if missing:
        raise ValueError(
            f"Missing database variables in .env: {', '.join(missing)}"
        )

    # URL.create handles special characters in passwords
    database_url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "loan_risk_db"),
    )

    engine = create_engine(
        database_url,
        pool_pre_ping=True,
        connect_args={"connect_timeout": 10},
    )

    return engine


# ============================================================
# 3. FETCH AGGREGATED PORTFOLIO METRICS
# ============================================================

def fetch_aggregated_metrics(engine):
    """
    Extract aggregated and PII-free credit risk
    metrics from PostgreSQL views.
    """

    print("   Testing PostgreSQL connection...")

    with engine.connect() as conn:

        print("   PostgreSQL connection successful!")

        # ----------------------------------------------------
        # A. Overall Portfolio KPIs
        # ----------------------------------------------------

        kpi_sql = text("""
            SELECT
                COUNT(*) AS total_applications,

                ROUND(
                    SUM(loan_amount) / 10000000.0, 2
                ) AS total_disbursed_cr,

                SUM(default_flag) AS defaulted_loans,

                ROUND(
                    100.0 * SUM(default_flag)
                    / NULLIF(COUNT(*), 0),
                    2
                ) AS default_rate_pct,

                ROUND(
                    SUM(
                        CASE
                            WHEN default_flag = 1
                            THEN loan_amount
                            ELSE 0
                        END
                    ) / 10000000.0,
                    2
                ) AS ead_cr,

                ROUND(AVG(cibil_score), 1) AS avg_cibil,

                ROUND(AVG(foir_pct), 2) AS avg_foir_pct,

                ROUND(
                    AVG(composite_risk_score), 1
                ) AS avg_risk_score

            FROM vw_loan_risk_scored;
        """)

        kpis = pd.read_sql(
            kpi_sql, conn
        ).to_dict(orient="records")[0]

        if not kpis["total_applications"]:
            raise ValueError(
                "No loan records found in vw_loan_risk_scored."
            )

        # ----------------------------------------------------
        # B. Monthly Default Trend
        # ----------------------------------------------------

        monthly_sql = text("""
            SELECT
                TO_CHAR(issue_date, 'YYYY-MM') AS year_month,

                COUNT(*) AS applications,

                ROUND(
                    SUM(loan_amount) / 10000000.0, 2
                ) AS disbursed_cr,

                ROUND(
                    100.0 * SUM(default_flag)
                    / NULLIF(COUNT(*), 0),
                    2
                ) AS default_rate_pct,

                ROUND(AVG(foir_pct), 2) AS avg_foir_pct

            FROM vw_loan_risk_scored

            GROUP BY 1

            ORDER BY 1 DESC

            LIMIT 6;
        """)

        monthly_trend = pd.read_sql(
            monthly_sql, conn
        ).to_dict(orient="records")

        # ----------------------------------------------------
        # C. Top 5 Pareto Risk Segments
        # ----------------------------------------------------

        pareto_sql = text("""
            SELECT
                risk_rank,
                loan_type,
                cibil_score_band,
                foir_band,
                total_loans,
                defaulted_loans,
                default_rate_pct,
                ead_lakhs,
                cumulative_ead_share_pct

            FROM vw_segment_pareto

            ORDER BY risk_rank ASC

            LIMIT 5;
        """)

        top_segments = pd.read_sql(
            pareto_sql, conn
        ).to_dict(orient="records")

        # ----------------------------------------------------
        # D. City Tier and Employment Breakdown
        # ----------------------------------------------------

        geo_emp_sql = text("""
            SELECT
                city_tier,
                employment_type,

                COUNT(*) AS applications,

                ROUND(
                    100.0 * SUM(default_flag)
                    / NULLIF(COUNT(*), 0),
                    2
                ) AS default_rate_pct,

                ROUND(
                    SUM(
                        CASE
                            WHEN default_flag = 1
                            THEN loan_amount
                            ELSE 0
                        END
                    ) / 100000.0,
                    2
                ) AS ead_lakhs

            FROM vw_loan_risk_scored

            GROUP BY 1, 2

            ORDER BY default_rate_pct DESC

            LIMIT 6;
        """)

        geo_emp_hotspots = pd.read_sql(
            geo_emp_sql, conn
        ).to_dict(orient="records")

    # --------------------------------------------------------
    # E. Prepare JSON Payload
    # --------------------------------------------------------

    metrics_payload = {
        "report_generated_date": datetime.now().strftime("%Y-%m-%d"),

        "currency_unit": "INR (Crores / Lakhs)",

        "portfolio_kpis": kpis,

        "recent_6_months_trend": monthly_trend,

        "top_5_pareto_risk_segments": top_segments,

        "top_city_tier_employment_hotspots": geo_emp_hotspots,
    }

    return metrics_payload


# ============================================================
# 4. GENERATE CREDIT RISK MEMO USING GEMINI AI
# ============================================================

def generate_memo_with_gemini(metrics_payload):
    """
    Send aggregated portfolio metrics to Gemini
    and generate an executive-ready credit risk memo.
    """

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is missing. "
            "Please add it to your .env file."
        )

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are a Senior Credit Risk Strategist at an Indian
retail lending NBFC/bank.

Analyze the anonymized, aggregated portfolio metrics JSON
below and prepare an executive-ready Monthly Credit Risk
Memo for the VP of Credit Risk and Underwriting Committee.

STRICT FORMATTING AND CONTENT RULES:

1. Write a short header containing:
   To, From, Date and Subject.

2. Write EXACTLY 5 concise, high-impact bullet points:

   Bullet 1:
   Overall Portfolio Health.
   Highlight total disbursement, default rate,
   defaulted loans and EAD.

   Bullet 2:
   Recent Monthly Trend Anomaly.
   Compare the latest month with previous months.
   Mention changes in default rate and application volume.

   Bullet 3:
   Top Pareto Risk Segment Driver.
   Identify the number one segment using the
   top_5_pareto_risk_segments data.
   Mention its default rate and cumulative EAD share.

   Bullet 4:
   Borrower and Geographic Vulnerability.
   Highlight CIBIL, FOIR, city-tier and employment
   stress pockets using available metrics.

   Bullet 5:
   Underwriting Policy Recommendations.
   Suggest 2-3 practical, quantified policy changes.
   Clearly identify proposed thresholds as recommendations,
   not as existing portfolio facts.
   Do not claim RBI endorsement of specific thresholds.

3. Use professional Indian banking terminology:
   Rs. Cr, Rs. Lakhs, CIBIL, FOIR and EAD.

4. Do not invent figures or assume missing information.

5. Do not describe default_flag as 90+ DPD unless
   the supplied data explicitly confirms that definition.

6. If a metric is unavailable, state that it is unavailable.

7. Keep the memo below 350 words.

AGGREGATED PORTFOLIO JSON:

{json.dumps(metrics_payload, indent=2, default=str)}
"""

    print(f"   Using Gemini model: {GEMINI_MODEL}")
    print("   Calling Gemini API...")

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
    )

    if not response.text:
        raise ValueError(
            "Gemini returned an empty response."
        )

    return response.text.strip()


# ============================================================
# 5. SANITIZE TEXT FOR PDF
# ============================================================

def sanitize_pdf_text(text_content):
    """
    Convert unsupported Unicode characters into
    characters supported by the Helvetica PDF font.
    """

    replacements = {
        "₹": "Rs. ",
        "—": "-",
        "–": "-",
        "’": "'",
        "‘": "'",
        "“": '"',
        "”": '"',
        "•": "-",
        "→": "->",
        "≤": "<=",
        "≥": ">=",
        "−": "-",
        "…": "...",
        "\u00a0": " ",
    }

    for old, new in replacements.items():
        text_content = text_content.replace(old, new)

    return text_content.encode(
        "latin-1",
        errors="replace"
    ).decode("latin-1")


# ============================================================
# 6. SAVE MARKDOWN AND PDF REPORTS
# ============================================================

def save_outputs(memo_text, metrics_payload):
    """
    Save the generated memo as Markdown and PDF.
    """

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # --------------------------------------------------------
    # A. Markdown Report
    # --------------------------------------------------------

    md_content = (
        "# Automated Monthly Credit Risk Memo\n\n"
        f"{memo_text}\n\n"
        "---\n"
        "*Generated automatically from PostgreSQL aggregated "
        "views (vw_loan_risk_scored, vw_segment_pareto) "
        "using Gemini API. No applicant-level PII transmitted.*\n"
    )

    MD_OUTPUT_PATH.write_text(
        md_content,
        encoding="utf-8"
    )

    # --------------------------------------------------------
    # B. PDF Report
    # --------------------------------------------------------

    pdf_safe_text = sanitize_pdf_text(memo_text)

    pdf = FPDF()

    pdf.set_auto_page_break(
        auto=True,
        margin=15
    )

    pdf.add_page()

    # Navy header banner
    pdf.set_fill_color(27, 54, 93)

    pdf.rect(
        0, 0, 210, 28,
        style="F"
    )

    pdf.set_text_color(255, 255, 255)

    pdf.set_font(
        "Helvetica",
        "B",
        13
    )

    pdf.set_xy(12, 9)

    pdf.cell(
        186,
        10,
        "RETAIL LENDING RISK COMMITTEE - MONTHLY CREDIT BRIEF"
    )

    # Main report body
    pdf.set_text_color(30, 41, 59)

    pdf.set_xy(12, 35)

    pdf.set_font(
        "Helvetica",
        size=10
    )

    pdf.multi_cell(
        186,
        6,
        pdf_safe_text
    )

    # Footer
    pdf.ln(6)

    pdf.set_font(
        "Helvetica",
        "I",
        8
    )

    pdf.set_text_color(100, 116, 139)

    total_loans = metrics_payload[
        "portfolio_kpis"
    ]["total_applications"]

    generated_date = metrics_payload[
        "report_generated_date"
    ]

    footer_text = (
        f"Source: loan_risk_db | "
        f"Total Loans: {total_loans:,} | "
        f"Generated: {generated_date} | "
        "Privacy: Aggregated Metrics Only."
    )

    pdf.multi_cell(
        186,
        5,
        footer_text
    )

    pdf.output(str(PDF_OUTPUT_PATH))


# ============================================================
# 7. MAIN EXECUTION
# ============================================================

def main():

    print("\n" + "=" * 65)

    print(
        "       AUTOMATED MONTHLY CREDIT RISK MEMO GENERATOR"
    )

    print("=" * 65)

    engine = None

    try:

        # Step 1: Connect to PostgreSQL
        print("\n1. Connecting to PostgreSQL...")

        engine = create_database_engine()

        # Step 2: Extract metrics
        print("\n2. Extracting aggregated portfolio metrics...")

        metrics = fetch_aggregated_metrics(engine)

        print(
            "   Portfolio metrics extracted successfully!"
        )

        # Step 3: Generate AI memo
        print("\n3. Sending aggregated JSON to Gemini AI...")

        memo = generate_memo_with_gemini(metrics)

        print("\n" + "=" * 65)

        print("              GENERATED CREDIT RISK MEMO")

        print("=" * 65)

        print(memo)

        print("=" * 65)

        # Step 4: Save reports
        print("\n4. Saving Markdown and PDF reports...")

        save_outputs(memo, metrics)

        print("\nSUCCESS! Reports generated successfully.")

        print(f"\nMarkdown Report: {MD_OUTPUT_PATH}")

        print(f"PDF Report:      {PDF_OUTPUT_PATH}")

        print("\n" + "=" * 65)

    except SQLAlchemyError as error:

        print("\nDATABASE CONNECTION ERROR!")

        print("Check your PostgreSQL configuration and SQL views.")

        print(f"Details: {error}")

    except Exception as error:

        print("\nERROR OCCURRED!")

        print(f"Error Type: {type(error).__name__}")

        print(f"Details: {error}")

        if "404" in str(error):
            print(
                "\nThe selected Gemini model may not be available "
                "for your API key. Check the models available "
                "in Google AI Studio."
            )

    finally:

        if engine is not None:
            engine.dispose()


if __name__ == "__main__":
    main()
