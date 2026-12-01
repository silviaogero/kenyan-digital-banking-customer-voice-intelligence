# Deployment data for Sauti Insights

This document describes the datasets the Streamlit app reads, where they come from and how they are prepared. The app reads only the `data/deployment/` folder and `models/final_model.joblib`. It never reads the raw review corpus or the training data.

## Files

| File | Rows | Written by | Purpose |
| --- | --- | --- | --- |
| `data/deployment/historical_reviews.csv` | one per review | `scripts/prepare_deployment_data.py` | Cleaned historical reviews for the dashboard pages |
| `data/deployment/human_labels.csv` | one per human-annotated review | `scripts/prepare_deployment_data.py` | Verified categories from manual annotation |
| `data/deployment/model_predictions.csv` | one per predicted review | prediction script (next step) | Model categories with confidence scores |
| `reports/deployment_data_checks.csv` | one per check | `scripts/prepare_deployment_data.py` | Result of every validation check |
| `reports/deployment_rejected_reviews.csv` | one per dropped record | `scripts/prepare_deployment_data.py` | Records removed from the dataset, with the reason |

Historical reviews, human labels and model predictions are kept in separate files joined on `review_id`. Verified labels never mix with predictions, and retraining the model means regenerating one file.

## Current contents

Generated on 2026-11-30 from `data/processed/kenyan_banking_reviews_processed.csv`, the anonymised working copy. The raw scrape, which holds `userName` and `userImage`, is not used.

| Item | Value |
| --- | --- |
| Reviews kept | 16,693 of 16,693 (0 rejected) |
| Equity Mobile | 10,600 reviews, 2024-12-30 to 2026-11-12 |
| KCB Mobile | 5,493 reviews, 2025-02-28 to 2026-11-12 |
| MCo-opCash Retail | 600 reviews, 2024-11-01 to 2026-10-13 |
| Ratings 1 / 2 / 3 / 4 / 5 | 2,747 / 597 / 875 / 1,744 / 10,730 |
| Repeated review texts kept | 5,829 (short reviews such as "good app" repeat) |
| Human labels | 1,500: 1,200 `reconciled_1200`, 200 `expansion_round_2`, 100 `expansion_round_3` |
| Human labels by category | POSITIVE_EXPERIENCE 692, APP_PERFORMANCE 301, LOGIN_AUTHENTICATION 205, SERVICE_LIMITATIONS 101, TRANSACTION_ISSUES 89, OTHER / UNCLEAR 70, CUSTOMER_SUPPORT 42 |

The source copy was already tidied and masked, so the preparation script left the review text unchanged. All 9 validation checks passed.

The three apps cover different periods and sizes, so the comparison pages should use shares and a common date window, not raw counts.

## Review fields (`historical_reviews.csv`)

| Field | Type | Rule |
| --- | --- | --- |
| `review_id` | text | Unique, not empty. Comes from the source `reviewId`. |
| `app_name` | text | One of `Equity Mobile`, `KCB Mobile`, `MCo-opCash Retail`. Package ids and spelling variants are mapped to these. |
| `review_text` | text | Not empty. HTML entities decoded, whitespace collapsed, emails, Kenyan phone numbers and digit strings of 9 or more masked (`[EMAIL]`, `[PHONE]`, `[NUMBER]`). Emojis, punctuation and case are kept. |
| `rating` | integer | Whole number from 1 to 5. |
| `review_date` | text | `YYYY-MM-DD`, the UTC calendar date, not in the future. |

Reviewer names, profile pictures and developer replies are not included.

## Human labels (`human_labels.csv`)

| Field | Meaning |
| --- | --- |
| `review_id` | Matches `historical_reviews.csv`. |
| `category` | The verified primary category. One of the 7 known categories. |
| `label_source` | Which annotation round the label came from. |

The labels come from the modelling data loader (`load_modelling_dataset`), which holds the 1,500 human-annotated reviews: the development reviews and the frozen test reviews. The model was trained on these reviews, so they always show their human label and never a prediction.

## Model predictions (`model_predictions.csv`)

| Field | Meaning |
| --- | --- |
| `review_id` | Matches `historical_reviews.csv`. |
| `predicted_category` | The highest-probability category. |
| `confidence` | Probability of the predicted category, from 0 to 1. |
| `prob_<CATEGORY>` | One probability column per category: `prob_APP_PERFORMANCE`, `prob_CUSTOMER_SUPPORT`, `prob_LOGIN_AUTHENTICATION`, `prob_OTHER_UNCLEAR`, `prob_POSITIVE_EXPERIENCE`, `prob_SERVICE_LIMITATIONS`, `prob_TRANSACTION_ISSUES`. |
| `model_name` | The model that made the prediction. |
| `predicted_at` | When the prediction was made. |

The model predicts 7 categories. FEES_CHARGES from the proposal is not one of them, because no fee reviews reached the labelled data.

## Combined view for the app

`load_deployment_data()` in `src/deployment/data.py` returns one row per review with these extra fields:

| Field | Meaning |
| --- | --- |
| `category` | The human label if one exists, otherwise the model prediction. |
| `category_source` | `human_annotated`, `model_prediction` or `unlabelled`. Show this in the app so predicted counts are never presented as verified. |
| `confidence` | Filled only for model predictions. |

## Input for new reviews

One review typed into the app and each row of a CSV upload use the same rules (`src/deployment/schema.py`):

| Field | Required | Rule |
| --- | --- | --- |
| `review_text` | yes | Not empty after tidying, at most 2,000 characters. |
| `app_name` | yes | Maps to one of the three standard names, otherwise rejected. |
| `rating` | no | Whole number from 1 to 5. |
| `review_date` | no | Any readable date, stored as `YYYY-MM-DD`. |
| `review_id` | no | A new id such as `new_1a2b3c4d5e6f` is generated when missing. |

`validate_new_review()` checks one review and returns the standard record or a list of errors. `validate_upload()` checks a whole CSV and returns the accepted rows and a table of rejected rows with the reason for each. A CSV must have `review_text` and `app_name` columns; column names are not case sensitive. A repeated `review_id` inside one upload is rejected after its first occurrence.

The app dropdown value is stored with the review for display and comparison, but the model uses the review text only. The app-name experiment in notebook 11 gave a negligible gain.

## Preparation steps

`scripts/prepare_deployment_data.py` does the following. It never changes the source or training files.

1. Read the review corpus and select the five fields.
2. Standardise app names, tidy and mask review text, convert ratings and dates.
3. Reject records with a missing id, an unrecognised app, empty text, an invalid rating, an unreadable date or a repeated `review_id`. Every rejection is written to `reports/deployment_rejected_reviews.csv` with its reason.
4. Keep repeated review texts from different reviewers. Short reviews such as "good app" genuinely repeat.
5. Load the human labels and check them against the cleaned reviews.
6. Run the validation checks and write `reports/deployment_data_checks.csv`.
7. Write the data files only if every check passes.

## Validation checks

- All three apps are present.
- `app_name` values are standardised.
- `review_id` is present and unique.
- No blank `review_text`.
- Ratings are whole numbers from 1 to 5.
- Dates are valid and not in the future.
- Human labels have a unique `review_id`.
- Every human label belongs to a review in the dataset.
- Human label categories are the known categories.

## How to run

Run from the project root:

```
python -m scripts.prepare_deployment_data --source path/to/reviews.csv
```

```
python -m pytest tests/test_deployment_data.py
```

## Sentiment (for dashboards only)

`data/deployment/review_sentiment.csv`, joined on `review_id`. The classifier does not use it:
adding a VADER score to the embeddings changed macro-F1 from 0.677 to 0.673.

| Column | Meaning |
| --- | --- |
| `sentiment_rating` | From the star rating: 1-2 negative, 3 neutral, 4-5 positive. The headline measure. |
| `sentiment_text` | From the review text with VADER: score of 0.05 or more positive, -0.05 or less negative, otherwise neutral. |
| `sentiment_score` | The VADER compound score, -1 to 1. |

VADER only understands English, so Kiswahili and Sheng reviews tend to score as neutral. Use
`sentiment_rating` for comparisons across apps and `sentiment_text` as a secondary view.

Run, from the project root (needs `pip install vaderSentiment`; add it to `requirements.txt`):

    python -m scripts.compute_sentiment

Use `--no-text` to write only the rating-based column.

## Predictions

`data/deployment/model_predictions.csv`, joined on `review_id`. One row for every review that has no
human label (15,193 reviews). Human-labelled reviews are never predicted, so a review is
either human-annotated or model-predicted, never both.

| Column | Meaning |
| --- | --- |
| `review_id` | Matches `historical_reviews.csv` |
| `predicted_category` | The most likely of the 7 categories |
| `confidence` | The highest probability, 0 to 1 |
| `prob_<CATEGORY>` | One probability per category (`prob_OTHER_UNCLEAR` is `OTHER / UNCLEAR`) |
| `model_name` | Which model made the prediction |
| `predicted_at` | UTC time of the run |

Run, from the project root (several minutes on a CPU):

    python -m scripts.predict_deployment_data

The file is written only if every check passes: the schema matches, each unlabelled review has exactly one
prediction, probabilities add up to 1, and every category is one of the 7.

## Model metrics

`data/deployment/model_metrics.json` feeds the Model information page: test macro-F1 with its 95% interval,
accuracy, macro precision, macro recall, weighted F1, per-category scores and the test confusion matrix.

The scores come from the model trained on the development reviews and scored once on the frozen 308-review
test set. The saved final model was retrained on all 1,500 labelled reviews, so it has no held-out score of
its own. Small categories have very few test reviews, so their scores are noisy.

Run, from the project root:

    python -m scripts.build_model_metrics

The script stops without writing if the macro-F1 differs from the 0.587 reported in notebook 10.

## Common date window

The apps cover different periods: Equity Mobile 2024-12-30 to 2026-11-12, KCB Mobile 2025-02-28 to
2026-11-12 and MCo-opCash Retail 2024-11-01 to 2026-10-13. Comparing them over their full histories would
mix different time periods, so comparisons between apps use the dates all three share:
**2025-02-28 to 2026-10-13**, both days included. KCB starts latest and MCo-opCash ends earliest.

| App | Reviews in the window |
| --- | --- |
| Equity Mobile | 9,079 |
| KCB Mobile | 5,015 |
| MCo-opCash Retail | 365 |
| All apps | 14,459 |

In code, from `src/deployment/data.py`:

    from src.deployment.data import load_deployment_data, filter_common_window

    window = filter_common_window(load_deployment_data())

`common_window(data)` works the window out from the data, and `filter_common_window` accepts other dates. The
data files are not changed.
