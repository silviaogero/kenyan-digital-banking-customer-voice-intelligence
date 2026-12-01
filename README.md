![Sauti Insights - Kenya Banking Review Dashboard](assets/sauti_insights_banner.png)

# Kenyan Digital Banking Customer Voice Intelligence

An NLP data science capstone (Group 2) that analyses Google Play Store reviews of three Kenyan mobile banking apps (**Equity Mobile**, **KCB Mobile** and **MCo-opCash**) to find out what customers complain about and praise, how that changes over time, and whether a model can classify reviews into issue categories automatically. The project follows the CRISP-DM process.

## Team

Group 2: Silvia Ogero, Sam Binyanya, Kevin Ngunjiri, Shalom Cheptoo.

## Project at a glance

| Item | Detail |
|---|---|
| Source | Google Play Store reviews, collected with `google-play-scraper` |
| Raw extraction | 13 November 2026, 15:48 |
| Reviews collected | 16,693 (Equity Mobile 10,600, KCB Mobile 5,493, MCo-opCash 600) |
| Review period | 1 November 2024 to 12 November 2026 |
| Manually labelled | 1,200 reviews (400 per app), reconciled after a second review |
| Task | Predict the issue category of a review from its text |

### Issue categories (reconciled labels)

| Category | Reviews |
|---|---|
| POSITIVE_EXPERIENCE | 691 |
| APP_PERFORMANCE | 200 |
| LOGIN_AUTHENTICATION | 144 |
| OTHER / UNCLEAR | 63 |
| SERVICE_LIMITATIONS | 53 |
| TRANSACTION_ISSUES | 28 |
| CUSTOMER_SUPPORT | 21 |

`FEES_CHARGES` was in the original annotation guide, but it has no reviews in the reconciled labels, so models using the reconciled file work with 7 categories. The classes are heavily imbalanced (57.6% positive), so macro-F1, not accuracy, is the headline metric.

## Repository structure

```
.
├── app/                  Streamlit app (planned)
├── assets/               Project banners and visual assets
├── data/
│   ├── raw/              Private scrape and the KBA survey files. Never committed
│   ├── processed/        Anonymised working data and EDA outputs
│   └── labelled/         Annotation workbooks, reconciled labels, QA files
├── documentation/        Annotation guidelines, quality assessment, Sheng glossary
├── models/               Saved models
├── notebooks/            CRISP-DM notebooks (see below)
├── presentation/         Slides and figures
├── src/
│   ├── config.py         Paths, categories and constants
│   ├── preprocessing/    pii.py, clean.py, repair_unicode.py
│   ├── modelling/        Baseline, model pipelines, splits, training
│   └── evaluation/       Metrics
├── tableau/              Dashboard files
├── tests/
├── requirements.txt      Core runtime, ML, NLP and Streamlit dependencies
└── requirements-dev.txt  Development, notebook and testing dependencies
```

## Getting started

1. Clone the repository and create a virtual environment (Python 3.10 or newer):
   ```bash
   python -m venv .venv
   # Windows (PowerShell)
   .\.venv\Scripts\Activate.ps1
   # macOS / Linux
   source .venv/bin/activate

## Data privacy

The raw scrape contains reviewer names and profile image links, so it is private:

- `data/raw/` and `*_raw.csv` are git-ignored. Ask the team for the raw file and place it at `data/raw/kenyan_banking_reviews_3banks_raw.csv`.
- `data/processed/` is git-ignored except the EDA outputs that were added deliberately.
- Developer replies often greet the reviewer by name ("Hi Mwangi, ..."), so dropping the name columns alone is not enough. The preprocessing step masks those names as well.
- Never commit, upload or put in a presentation any file that contains `userName` or `userImage`.

## Preprocessing (`src/preprocessing/`)

Preprocessing turns the private raw file into the anonymised dataset that every later notebook uses. Read and run the files in this order.

**1. `src/config.py`.** The single place for paths (`RAW_CSV`, `PROCESSED_CSV`, the label workbooks), the app and category lists, the identifying columns that must be dropped (`userName`, `userImage`) and the random seed (42). Every other module imports from it, so notebooks and scripts cannot disagree about a file name or a category spelling.

**2. `src/preprocessing/pii.py`.** Masks personal information in text:

| What | Replaced with |
|---|---|
| The reviewer's own name inside their review | `[NAME]` |
| The name in a reply greeting ("Hi John", "Dear Mary") | `[NAME]` |
| Email addresses | `[EMAIL]` |
| Kenyan phone numbers (`07xx`, `01xx`, `+254...`) | `[PHONE]` |
| Any other run of 9 or more digits (accounts, IDs) | `[NUMBER]` |

A list of common words and an allowlist of greeting words ("there", "customer", "Equity" and so on) stops ordinary words from being masked by mistake. `find_residual_pii` checks that nothing slipped through.

**3. `src/preprocessing/clean.py`.** Builds the processed dataset from the raw file. It validates the required columns, masks personal information using `pii.py`, standardises whitespace, calculates `review_length`, adds `content_emoji_text` (emojis converted to text, with the original `content` left unchanged), parses the `at` and `repliedAt` dates, and drops `userName`, `userImage` and `reviewCreatedVersion`. Run it with:

```bash
python -m src.preprocessing.clean
```

It reads `data/raw/kenyan_banking_reviews_3banks_raw.csv` and writes `data/processed/kenyan_banking_reviews_processed.csv`, then prints the shape, the columns and the number of missing review texts.

**Processed columns:** `reviewId`, `content`, `content_emoji_text`, `score`, `thumbsUpCount`, `at`, `replyContent`, `repliedAt`, `appVersion`, `app_name`, `review_length`.

**`src/preprocessing/repair_unicode.py`.** Restores emojis and characters that were corrupted in the annotation workbook, by matching on `reviewId` against the original text. Run with `python -m src.preprocessing.repair_unicode`.

## Notebooks

| Notebook | CRISP-DM phase | Purpose |
|---|---|---|
| `01_data_collection_google_play_scraper` | Data collection | Scrape the reviews |
| `02_kba_data_extraction` | Business understanding | Extract figures from the KBA customer satisfaction survey |
| `03_data_understanding` | Data understanding | Profile the raw dataset |
| `04_data_preparation` | Data preparation | Inspect, clean and anonymise the data |
| `05_exploratory_analysis` | Data understanding | EDA questions 1 to 3, with Tableau exports |
| `06_manual_annotation` | Data preparation | Sampling and annotation |
| `07_emoji_representation_experiments` | Modelling | Emoji handling experiments |
| `08_annotation_quality_assessment` | Data preparation | Annotator agreement and Cohen's kappa |
| `09_sheng_codeswitching_analysis` | Data understanding | Sheng and code-switching analysis |
| `10_baselines_and_model_comparison` | Modelling and evaluation | Baselines and model comparison |

Run the notebooks from inside the `notebooks/` folder.

## Modelling (`src/modelling/`, `src/evaluation/`)

- **Baseline:** a majority-class classifier, the floor any real model must beat.
- **Models:** TF-IDF features with Logistic Regression, Multinomial Naive Bayes and Linear SVM.
- **Splits:** stratified and group-aware, so identical review texts never sit on both sides of a split.
- **Evaluation:** macro-F1, per-class precision and recall, and the confusion matrix.
- **Labels:** the reconciled workbook `data/labelled/kenyan_banking_reviews_annotation_reconciled.xlsx`.

## Project status

| Phase | Status |
|---|---|
| Data collection and understanding | Done |
| Data preparation | Done |
| Annotation and quality assessment | Done |
| EDA questions 1 to 3 | Done |
| Baselines and model comparison | In progress |
| Tableau dashboards | In progress |
| MVP | In progress |
| Streamlit app | Planned (stretch goal) |
| Final report and presentation | Planned |

## Data sources and licence

Review data comes from public Google Play Store listings. The project is released under the licence in `LICENSE`.

## Kanban Workflow
https://app.clickup.com/90152682243/v/b/6-1200970000014832-2 


## Tableau Dashboards 

https://public.tableau.com/app/profile/kevin.ngunjiri/viz/KenyanDigitalBankingCustomerVoiceIntelligence/DB1-CustomerSatisfactionAnalysis

