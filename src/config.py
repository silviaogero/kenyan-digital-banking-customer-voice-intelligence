"""Central configuration: paths, category list and constants shared by every stage.

Keeping these in one place means notebooks, the pipeline and the tests can never
disagree about a file name or a category spelling.
"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# --------------------------------------------------------------------------- #
# Directories
# --------------------------------------------------------------------------- #
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"  # private, never committed (contains userName / userImage)
INTERIM_DIR = DATA_DIR / "interim"  # scratch outputs, never committed
PROCESSED_DIR = DATA_DIR / "processed"
LABELLED_DIR = DATA_DIR / "labelled"
EXTERNAL_DIR = DATA_DIR / "external"  # public third-party material, e.g. KBA survey extracts
DOCS_DIR = PROJECT_ROOT / "documentation"
ANNOTATION_DOCS_DIR = DOCS_DIR / "annotation"
REPORTS_DIR = PROJECT_ROOT / "reports"
MODELS_DIR = PROJECT_ROOT / "models"

# --------------------------------------------------------------------------- #
# Files
# --------------------------------------------------------------------------- #
RAW_CSV = RAW_DIR / "kenyan_banking_reviews_3banks_raw.csv"
PROCESSED_CSV = PROCESSED_DIR / "kenyan_banking_reviews_processed.csv"

ANNOTATION_SAMPLE_CSV = LABELLED_DIR / "kenyan_banking_reviews_annotation_sample_1200.csv"
ANNOTATION_XLSX = LABELLED_DIR / "kenyan_banking_reviews_annotation.xlsx"
ANNOTATION_RECONCILED_XLSX = LABELLED_DIR / "kenyan_banking_reviews_annotation_reconciled.xlsx"
ANNOTATION_REPAIRED_XLSX = LABELLED_DIR / "kenyan_banking_reviews_annotation_repaired.xlsx"
QA_ANNOTATOR_A_XLSX = LABELLED_DIR / "quality_assessment_annotater_A.xlsx"
QA_ANNOTATOR_B_XLSX = LABELLED_DIR / "quality_assessment_annotater_B.xlsx"

PRIMARY_DISAGREEMENT_LOG = ANNOTATION_DOCS_DIR / "disagreements_log.xlsx"
SECONDARY_DISAGREEMENT_LOG = ANNOTATION_DOCS_DIR / "secondary_category_disagreement_log.xlsx"

FINAL_PIPELINE_JOBLIB = MODELS_DIR / "final_pipeline.joblib"
NEXT_ANNOTATION_BATCH_CSV = LABELLED_DIR / "next_annotation_batch.csv"

# --------------------------------------------------------------------------- #
# Schema and vocabulary
# --------------------------------------------------------------------------- #
APPS = ["Equity Mobile", "KCB Mobile", "MCo-opCash"]

# Spelling must match the annotation guide and the annotation workbook exactly.
CATEGORIES = [
    "LOGIN_AUTHENTICATION",
    "APP_PERFORMANCE",
    "TRANSACTION_ISSUES",
    "FEES_CHARGES",
    "CUSTOMER_SUPPORT",
    "SERVICE_LIMITATIONS",
    "POSITIVE_EXPERIENCE",
    "OTHER / UNCLEAR",
]
RECONCILED_CATEGORIES = [
    "LOGIN_AUTHENTICATION",
    "APP_PERFORMANCE",
    "TRANSACTION_ISSUES",
    "CUSTOMER_SUPPORT",
    "SERVICE_LIMITATIONS",
    "POSITIVE_EXPERIENCE",
    "OTHER / UNCLEAR",
]
NO_SECONDARY = "NO_SECONDARY_CATEGORY"

RAW_REQUIRED_COLUMNS = ["reviewId", "content", "score", "at", "app_name"]
# Columns that identify a reviewer and must never reach a shared file.
IDENTIFYING_COLUMNS = ["userName", "userImage"]

# Categories too small to model or evaluate reliably are reported both ways:
# as labelled, and with these merges applied. The merge is a modelling decision
# for the team; it is applied only for the "merged" experiment scheme.
RARE_CLASS_MERGE = {"FEES_CHARGES": "TRANSACTION_ISSUES"}
RARE_CLASS_THRESHOLD = 10

SHORT_REVIEW_WORDS = 5  # reviews below this are "short" in the proposal's descriptive profile
RANDOM_STATE = 42
