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

# Modelling-only expansion. The reconciled 1,200 above stays frozen for EDA;
# extra labels collected for modelling live only in these files.
EXPANSION_DIR = LABELLED_DIR / "modelling_expansion"
MODELLING_EXPANSION_XLSX = LABELLED_DIR / "kenyan_banking_reviews_modelling_expansion.xlsx"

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

# --------------------------------------------------------------------------- #
# Text & EDA Stopwords (English + Swahili/Sheng + generic banking/praise)
# --------------------------------------------------------------------------- #
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

SWAHILI_SHENG_STOPWORDS = {
    "ni", "na", "kwa", "ya", "wa", "za", "la", "cha", "vya", "pa", "ku",
    "sana", "tu", "pia", "kama", "lakini", "au", "hii", "hizi", "hiyo",
    "hilo", "ile", "wale", "yake", "yangu", "wangu", "zangu", "wetu",
    "kwenye", "katika", "kutoka", "hadi", "mpaka", "tena", "sasa", "bado",
    "ndio", "hapana", "mimi", "wewe", "yeye", "sisi", "nyinyi", "wao",
    "nina", "una", "ana", "tuna", "wana", "niko", "uko", "ako", "tuko",
    "wako", "kuna", "hakuna", "iko", "haiko", "hata", "kabisa", "mno",
    "basi", "je", "ebu", "hebu", "ati", "kwani", "mbona", "ndo", "ndiyo",
    "si", "sio", "siyo", "hapa", "pale", "kule", "vile", "hivyo", "hivi",
    "manze", "maze", "buda", "msee", "bana", "aki", "wallahi", "sawa",
}

GENERIC_BANKING_STOPWORDS = {
    "app", "apps", "application", "bank", "banking", "mobile", "equity",
    "kcb", "coop", "co", "op", "mcoopcash", "mco", "opcash", "cash",
    "good", "nice", "great", "best", "love", "awesome", "excellent",
    "perfect", "amazing", "cool", "super", "fine", "ok", "okay", "wow",
    "thanks", "thank", "please", "pls", "plz", "kindly", "hello", "hi",
    "very", "really", "just", "use", "using", "used", "make", "get",
    "got", "like", "one", "even", "much", "well", "better", "still",
    "im", "ive", "dont", "cant", "wont", "doesnt", "didnt", "isnt",
    "am", "ur", "u", "r", "n",
}

STOPWORDS = set(ENGLISH_STOP_WORDS) | SWAHILI_SHENG_STOPWORDS | GENERIC_BANKING_STOPWORDS
