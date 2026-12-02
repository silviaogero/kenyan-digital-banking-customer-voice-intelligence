![Sauti Insights - Kenya Banking Review Dashboard](assets/sauti_insights_banner.png)

# Sauti Insights: Kenyan Digital Banking Customer Voice Intelligence

> *Hear the customer. Understand the experience.*

**Sauti Insights** is an end-to-end Natural Language Processing (NLP) capstone project by **Group 2** that analyses Google Play Store customer reviews for Kenya's three leading mobile banking applications—**Equity Mobile**, **KCB Mobile**, and **MCo-opCash**. Following the **CRISP-DM** methodology, the project transforms unstructured, multilingual customer feedback (English, Kiswahili, Sheng, and emojis) into structured issue categories and actionable product insights.

**Quick Links:** [Tableau Dashboards](https://public.tableau.com/app/profile/kevin.ngunjiri/viz/KenyanDigitalBankingCustomerVoiceIntelligence/DB1-CustomerSatisfactionAnalysis) · [ClickUp Kanban Board](https://app.clickup.com/90152682243/v/b/6-1200970000014832-2) · Streamlit App *(Deployment in progress)*

---

## 1. Business Understanding

### Problem Statement & Motivation
Mobile banking is the primary digital touchpoint for millions of Kenyans, yet customer feedback on the Google Play Store is high-volume, unstructured, and frequently mixes English, Kiswahili, Sheng, and emojis. Manually reading thousands of reviews to identify recurring pain points—such as failed transactions, login lockouts, or app crashes—is slow, subjective, and difficult to scale.

### Target Applications
This project analyses customer reviews across three major Kenyan mobile banking apps:
- **Equity Mobile** (Equity Bank)
- **KCB Mobile** (KCB Bank)
- **MCo-opCash** (Co-operative Bank)

### Project Objectives
1. **Uncover Customer Pain Points & Praise:** Identify the dominant themes driving positive and negative customer experiences across the three apps.
2. **Track Trends Over Time:** Measure how customer sentiment and specific complaint categories evolve across app versions and time periods.
3. **Automate Issue Classification:** Build and evaluate NLP machine learning models capable of automatically classifying incoming reviews into standardised issue categories.
4. **Deliver Decision-Ready Insights:** Surface model predictions and comparative bank analytics through interactive Tableau dashboards and a Streamlit web application.

---

## 2. Data Understanding

### Dataset at a Glance

| Item | Detail |
|---|---|
| Primary Source | Google Play Store reviews, collected via `google-play-scraper` |
| Secondary Context | Kenya Bankers Association (KBA) Customer Satisfaction Survey |
| Raw Extraction Date | 13 November 2026, 15:48 |
| Total Reviews Collected | 16,693 (Equity Mobile: 10,600 · KCB Mobile: 5,493 · MCo-opCash: 600) |
| Review Period | 1 November 2024 to 12 November 2026 |
| Manually Labelled Sample | 1,200 reviews (400 per app), reconciled after independent review |
| ML Task | Multi-class text classification into 7 customer issue categories |

### The 7 Customer Issue Categories (Reconciled Labels)

| Category | Reviews | Share | Description |
|---|---:|---:|---|
| `POSITIVE_EXPERIENCE` | 691 | 57.6% | General praise, satisfaction, and positive feedback |
| `APP_PERFORMANCE` | 200 | 16.7% | Crashes, freezing, slow loading, bugs, and update issues |
| `LOGIN_AUTHENTICATION` | 144 | 12.0% | OTP failures, biometric/PIN errors, and account lockouts |
| `OTHER / UNCLEAR` | 63 | 5.3% | Ambiguous, off-topic, or unclassifiable reviews |
| `SERVICE_LIMITATIONS` | 53 | 4.4% | Missing features, unsupported services, or usability gaps |
| `TRANSACTION_ISSUES` | 28 | 2.3% | Failed transfers, delayed M-Pesa/bank payments, reversals |
| `CUSTOMER_SUPPORT` | 21 | 1.8% | Unresponsive support, poor issue resolution, branch referrals |

> **Note:** `FEES_CHARGES` was included in the initial annotation guide but had zero reconciled examples, so modelling operates on the 7 active categories above. Because `POSITIVE_EXPERIENCE` accounts for 57.6% of labelled reviews, **Macro-F1**—rather than accuracy—is used as the headline evaluation metric.

---

## 3. Data Preparation

### Data Privacy & PII Masking (`src/preprocessing/pii.py`)
Raw Play Store scrapes contain reviewer names and profile image URLs and are strictly excluded from version control (`data/raw/` and `*_raw.csv` are git-ignored). Because developer replies often greet reviewers by name (e.g., *"Hi Mwangi, ..."*), dropping metadata columns alone is insufficient. `pii.py` automatically masks:
- Reviewer names inside reviews and reply greetings → `[NAME]`
- Email addresses → `[EMAIL]`
- Kenyan phone numbers (`07xx`, `01xx`, `+254...`) → `[PHONE]`
- Runs of 9+ digits (account numbers, national IDs) → `[NUMBER]`

`find_residual_pii` validates that no personal identifiers slip through. Never commit or share any file containing `userName` or `userImage`.

### Cleaning, Unicode Repair & Local Language Processing
- **Pipeline (`src/preprocessing/clean.py`):** Validates schemas, runs PII masking, standardises whitespace, computes `review_length`, generates `content_emoji_text` (converting emojis to text descriptions while preserving raw `content`), parses `at` and `repliedAt` timestamps, and drops identifying columns.
- **Unicode Repair (`src/preprocessing/repair_unicode.py`):** Restores emojis and special characters corrupted during spreadsheet annotation by matching on `reviewId`.
- **Sheng & Code-Switching (`notebooks/09_sheng_codeswitching_analysis.ipynb`):** Documents Kenyan Sheng and Kiswahili-English code-switching patterns in `data/processed/sheng_glossary_reviewed.csv`.

### Manual Annotation & Quality Assessment
A stratified sample of 1,200 reviews (400 per app) was manually annotated and reconciled (`data/labelled/kenyan_banking_reviews_annotation_reconciled.xlsx`). Inter-annotator agreement was audited on a 120-review spot-check (`reports/annotation_quality.json`):
- **Primary Issue Category:** **88.33%** exact agreement, **Cohen's κ = 0.804** (95% CI: `0.711–0.890`, *substantial* agreement).
- **Secondary Issue Category:** **91.67%** exact agreement, **Cohen's κ = 0.536** (*moderate* agreement).

---

## 4. Modelling & Methodology

### Feature Representation
- **TF-IDF Baselines:** Word n-grams (`B1`, `M1`, `M2`) and combined Word + Character n-grams (`M3`) to capture misspellings, morphological variants, and Sheng slang.
- **Emoji Representation (`src/features/emoji.py`):** Controlled experiments comparing raw emojis, emoji text descriptions, and engineered emoji features showed converting emojis to text descriptions delivered the best TF-IDF performance (Macro-F1 `0.371` vs. `0.368` raw and `0.349` engineered).
- **Multilingual Sentence Embeddings (`src/modelling/embedding_model.py`):** Dense semantic embeddings generated with `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` to capture English, Kiswahili, and code-switched reviews in a shared vector space.

### Validation Strategy
All models were evaluated using **stratified, group-aware cross-validation** (`src/modelling/splits.py`), ensuring identical or near-duplicate review texts never leak across training and validation folds. Class-balanced weighting (`class_weight='balanced'`) was tested across linear classifiers to counter the severe class imbalance.

---

## 5. Evaluation & Limitations

### Model Comparison (Cross-Validation Results)

All 10 models were evaluated on the exact same cross-validation folds in `notebooks/10_baselines_and_model_comparison.ipynb`:

| Model | Accuracy | Macro Precision | Macro Recall | **Macro-F1** | Weighted F1 | Macro-F1 Std |
|---|---:|---:|---:|---:|---:|---:|
| **E1 Multilingual embeddings + Logistic Regression (balanced)** | **0.788** | **0.664** | **0.713** | **0.677** | **0.796** | **0.029** |
| M3b Word + Character TF-IDF + Logistic Regression (balanced) | 0.755 | 0.622 | 0.647 | 0.628 | 0.760 | 0.029 |
| B1b Word TF-IDF + Logistic Regression (balanced) | 0.730 | 0.602 | 0.636 | 0.606 | 0.739 | 0.033 |
| M2b Word TF-IDF + Linear SVM (balanced) | 0.749 | 0.615 | 0.606 | 0.604 | 0.746 | 0.037 |
| M2 Word TF-IDF + Linear SVM | 0.746 | 0.653 | 0.564 | 0.585 | 0.731 | 0.031 |
| M3 Word + Character TF-IDF + Logistic Regression | 0.768 | 0.702 | 0.552 | 0.577 | 0.745 | 0.051 |
| B1 Word TF-IDF + Logistic Regression | 0.718 | 0.645 | 0.465 | 0.490 | 0.683 | 0.034 |
| M1 Word TF-IDF + Multinomial Naive Bayes | 0.671 | 0.484 | 0.357 | 0.344 | 0.604 | 0.019 |
| B0r Stratified random (baseline) | 0.267 | 0.154 | 0.154 | 0.154 | 0.268 | 0.019 |
| B0 Majority class (baseline) | 0.423 | 0.060 | 0.143 | 0.085 | 0.251 | 0.000 |

**Selected Production Model (`models/final_model.joblib`):** `E1 Multilingual embeddings + Logistic Regression (balanced)` outperforms every TF-IDF model and beats the `B1` baseline by **+0.187 Macro-F1**, demonstrating the clear advantage of multilingual semantic embeddings on Kenyan banking reviews.

### Key Limitations
- **Class Imbalance & Small Minority Classes:** `CUSTOMER_SUPPORT` (21 reviews) and `TRANSACTION_ISSUES` (28 reviews) have very few training examples, making per-class recall harder to stabilise than majority classes.
- **Uneven App Volume:** MCo-opCash had 600 scraped reviews compared to 10,600 for Equity Mobile and 5,493 for KCB Mobile, though stratified sampling (400 per app) mitigated this during annotation.
- **Sheng & Code-Switching Ambiguity:** Informal Kenyan slang, sarcasm, and very short reviews (e.g., 1–2 words) remain challenging even for multilingual sentence transformers.
- **Single-Label Primary Classification:** Some reviews mention multiple issues (e.g., a failed transaction followed by poor customer support), which a single primary label only partially captures.

---

## 6. Deployment

### Streamlit Application (`app/`)
The interactive **Sauti Insights** Streamlit application is designed to bring the classification model and EDA insights to banking product and CX teams with the following planned features:
- **Live Review Classifier:** Paste any customer review (English, Kiswahili, or Sheng) to predict its issue category and confidence scores in real time using `models/final_model.joblib`.
- **Bank-by-Bank Comparison:** Compare issue distributions, average star ratings, and sentiment trends across Equity Mobile, KCB Mobile, and MCo-opCash.
- **Trend & Version Explorer:** Filter complaints by date range and app version to spot post-release regressions.

- **Deployed App Link:** *Coming soon (deployment in progress).*
- **Application Screenshots:** *To be added to `assets/` once the Streamlit UI is finalised.*

### Tableau Dashboards
Interactive visualisations of customer satisfaction, issue breakdowns, and rating trends are published on Tableau Public:
- [Kenyan Digital Banking Customer Voice Intelligence — Tableau Public](https://public.tableau.com/app/profile/kevin.ngunjiri/viz/KenyanDigitalBankingCustomerVoiceIntelligence/DB1-CustomerSatisfactionAnalysis)

---

## Repository Structure

```text
.
├── app/                  Streamlit web application (in development)
├── assets/               Project banner and application screenshots
├── data/
│   ├── raw/              Private raw scrape and KBA survey files (git-ignored)
│   ├── processed/        Anonymised working datasets, EDA outputs, Sheng glossary
│   └── labelled/         Annotation workbooks, reconciled labels, QA files
├── documentation/        Annotation guidelines, quality assessment, Sheng glossary
├── models/               Saved production model (final_model.joblib)
├── notebooks/            CRISP-DM Jupyter notebooks (01–10)
├── presentation/         Project slides and figures
├── reports/              Annotation QA metrics and experiment result tables
├── scripts/              Standalone runnable scripts (experiments, Tableau export, word clouds)
├── src/
│   ├── config.py         Centralised paths, categories, and constants
│   ├── analysis/         EDA modules: prep, tables, plots, term analysis, Tableau exports
│   ├── evaluation/       Model evaluation metrics
│   ├── features/         Emoji feature engineering (emoji.py)
│   ├── modelling/        Baselines, pipelines, embeddings, group-aware splits
│   └── preprocessing/    pii.py, clean.py, repair_unicode.py
├── tableau/              Tableau workbook files
├── tests/                Unit test suite (56 tests)
├── requirements.txt      Core runtime, ML, NLP, and Streamlit dependencies
└── requirements-dev.txt  Development, notebook, and testing dependencies
```

### CRISP-DM Notebooks

| Notebook | CRISP-DM Phase | Purpose |
|---|---|---|
| `01_data_collection_google_play_scraper` | Data Collection | Scrape Google Play Store reviews |
| `02_kba_data_extraction` | Business Understanding | Extract benchmarks from KBA customer satisfaction survey |
| `03_data_understanding` | Data Understanding | Profile raw dataset distributions and missingness |
| `04_data_preparation` | Data Preparation | Clean, standardise, and anonymise reviews |
| `05_exploratory_analysis` | Data Understanding | EDA questions 1–3 and word clouds. Calls `src/analysis`; see `documentation/eda_workflow.md` |
| `06_manual_annotation` | Data Preparation | Stratified sampling and annotation workbook setup |
| `07_emoji_representation_experiments` | Modelling | Compare emoji retention, text conversion, and features |
| `08_annotation_quality_assessment` | Data Preparation | Inter-annotator agreement and Cohen's kappa |
| `09_sheng_codeswitching_analysis` | Data Understanding | Sheng and Kiswahili code-switching analysis |
| `10_baselines_and_model_comparison` | Modelling & Evaluation | 10-model cross-validation comparison and final model export |
| `11_evaluation_and_stretch_goals` | Evaluation | Final model evaluation, error analysis, and stretch-goal experiments |

---

## Installation & Usage

1. **Clone the repository and create a virtual environment (Python 3.10+):**
   ```bash
   git clone <repository-url>
   cd kenyan-banking-voice-intelligence
   python -m venv .venv

   # Windows (PowerShell)
   .\.venv\Scripts\Activate.ps1

   # macOS / Linux
   source .venv/bin/activate
   ```
2. **Install dependencies:**
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```
   *(For running notebooks and unit tests, install the dev dependencies instead—this automatically includes `requirements.txt`):*
   ```bash
   pip install -r requirements-dev.txt
   ```
3. **Run core scripts from the repository root** (so `src` imports resolve cleanly):
   ```bash
   # Run preprocessing (requires private raw CSV in data/raw/)
   python -m src.preprocessing.clean

   # Run emoji representation experiments
   python scripts/run_emoji_experiment.py

   # Regenerate the Tableau CSVs and the word-cloud images from the EDA
   python -m scripts.export_tableau
   python -m scripts.generate_wordclouds
   ```
4. **Verify your environment with the unit test suite:**
   ```bash
   python -m pytest
   ```
5. **Launch the Streamlit app (once available in `app/`):**
   ```bash
   streamlit run app/app.py
   ```

---

## Technologies Used

- **Language & Data:** Python 3.10+, Pandas, NumPy, SciPy, OpenPyXL
- **Data Collection & Extraction:** `google-play-scraper`, PyMuPDF (`fitz`), `pdfplumber`
- **NLP & Machine Learning:** Scikit-learn, `sentence-transformers`, PyTorch, Transformers, NLTK, VADER, `emoji`, LIME, Joblib
- **Visualisation & Deployment:** Streamlit, Tableau Public, Matplotlib, Seaborn, Plotly, WordCloud
- **Testing & Workflow:** Pytest, Jupyter, Git/GitHub, ClickUp

---

## Contributors & Data Sources

- **Team:** Group 2 — Moringa School Data Science Full-Time Cohort 17 (`DSF-FT-17`): Silvia Ogero, Sam Binyanya, Kevin Ngunjiri, Shalom Cheptoo.
- **Data Sources:** Public Google Play Store reviews for Equity Mobile, KCB Mobile, and MCo-opCash; Kenya Bankers Association (KBA) Customer Satisfaction Survey.
- **Licence:** Released under the licence in [`LICENSE`](LICENSE).