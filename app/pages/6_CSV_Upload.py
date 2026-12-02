"""
Sauti Insights - CSV Upload

Purpose:
Upload customer reviews from a CSV file, validate the records
against the shared deployment schema, classify accepted reviews,
and calculate rating-based and text-based sentiment.
"""

# ============================================================
# 1. IMPORTS AND PROJECT CONFIGURATION
# ============================================================

from pathlib import Path
import sys
from io import BytesIO

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.utils.ui import apply_app_style, render_sidebar

from src.deployment.inference import (
    classify_reviews,
    load_classification_resources,
)

from src.deployment.schema import (
    UPLOAD_REQUIRED_COLUMNS,
    UPLOAD_OPTIONAL_COLUMNS,
    validate_upload,
)

from src.deployment.sentiment import build_sentiment


@st.cache_resource(show_spinner="Loading the classification model...")
def get_classification_resources():
    """Load the existing classifier and matching text encoder once."""
    return load_classification_resources()


from src.deployment.dataset_manager import (
    add_uploaded_reviews,
    get_dataset_summary,
)


# ============================================================
# 2. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="CSV Upload | Sauti Insights",
    page_icon="📁",
    layout="wide",
)

apply_app_style()
render_sidebar()


# ============================================================
# 3. PAGE HEADER
# ============================================================

st.title("📁 CSV Upload")

st.write(
    """
    Upload a CSV file containing customer reviews from
    supported Kenyan digital banking applications.

    Uploaded records are validated before proceeding to
    model classification and sentiment analysis.
    """
)

st.divider()


# ============================================================
# 4. UPLOAD REQUIREMENTS
# ============================================================

st.header("1. Upload Requirements")

st.write("Your CSV file must contain the following columns:")

col1, col2 = st.columns(2)

with col1:
    st.markdown("**Required columns**")
    for column in UPLOAD_REQUIRED_COLUMNS:
        st.write(f"- `{column}`")

with col2:
    st.markdown("**Optional columns**")
    for column in UPLOAD_OPTIONAL_COLUMNS:
        st.write(f"- `{column}`")

st.info(
    """
    Supported applications:
    - Equity Mobile
    - KCB Mobile
    - MCo-opCash Retail

    Ratings must be between 1 and 5. Review text must not
    exceed 2,000 characters. Emails and Kenyan phone numbers
    are masked during validation.
    """
)

st.caption(
    "Column names are case-insensitive. Extra CSV columns "
    "are ignored by the shared upload validator."
)

st.divider()


# ============================================================
# 5. CSV FILE UPLOAD
# ============================================================

st.header("2. Select CSV File")

uploaded_file = st.file_uploader(
    "Choose a customer reviews CSV file",
    type=["csv"],
    help="Upload a CSV containing review_text and app_name.",
    key="customer_reviews_csv",
)


# ============================================================
# 6. CSV READING AND VALIDATION
# ============================================================

if uploaded_file is not None:

    st.write(f"**Selected file:** {uploaded_file.name}")

    if st.button(
        "Validate CSV",
        type="primary",
        use_container_width=True,
        key="validate_uploaded_csv",
    ):

        # Clear all previous upload and processing results.
        # This prevents stale predictions from being displayed
        # against a newly uploaded file.
        st.session_state.pop("uploaded_reviews", None)
        st.session_state.pop("uploaded_rejections", None)
        st.session_state.pop("uploaded_filename", None)
        st.session_state.pop("classified_reviews", None)
        st.session_state.pop("processed_reviews", None)

        try:
            with st.spinner("Reading and validating CSV..."):

                file_bytes = uploaded_file.getvalue()

                if not file_bytes:
                    raise ValueError("The uploaded CSV file is empty.")

                raw_data = pd.read_csv(
                    BytesIO(file_bytes),
                    encoding="utf-8-sig",
                )

                if raw_data.empty:
                    raise ValueError(
                        "The CSV file does not contain any review records."
                    )

                # Apply the shared project validation rules.
                accepted_data, rejected_data = validate_upload(raw_data)

                # Save validation results in the current session.
                st.session_state["uploaded_reviews"] = accepted_data
                st.session_state["uploaded_rejections"] = rejected_data
                st.session_state["uploaded_filename"] = uploaded_file.name

        except UnicodeDecodeError:
            st.error(
                "Unable to read the CSV encoding. "
                "Please save the file using UTF-8 encoding."
            )

        except pd.errors.ParserError:
            st.error(
                "The CSV file could not be parsed. "
                "Check its delimiters and formatting."
            )

        except ValueError as error:
            st.error(str(error))

        except Exception as error:
            st.error("CSV validation could not be completed.")
            st.exception(error)


# ============================================================
# 7. VALIDATION SUMMARY
# ============================================================

if "uploaded_reviews" in st.session_state:

    accepted_data = st.session_state["uploaded_reviews"]
    rejected_data = st.session_state["uploaded_rejections"]

    total_records = len(accepted_data) + len(rejected_data)

    st.divider()
    st.header("3. Validation Summary")

    st.caption(
        f"File: {st.session_state['uploaded_filename']}"
    )

    metric1, metric2, metric3 = st.columns(3)

    metric1.metric(
        "Total Records",
        f"{total_records:,}",
    )

    metric2.metric(
        "Accepted Records",
        f"{len(accepted_data):,}",
    )

    metric3.metric(
        "Rejected Records",
        f"{len(rejected_data):,}",
    )

    if not accepted_data.empty:
        st.success(
            f"{len(accepted_data):,} records passed validation."
        )

    if not rejected_data.empty:
        st.warning(
            f"{len(rejected_data):,} records were rejected. "
            "Review the reasons below."
        )

    if accepted_data.empty:
        st.error(
            "No valid records were found. "
            "Please correct the CSV and upload it again."
        )

    # --------------------------------------------------------
    # ACCEPTED RECORDS
    # --------------------------------------------------------

    st.subheader("Accepted Reviews")

    if not accepted_data.empty:

        st.dataframe(
            accepted_data.head(20),
            use_container_width=True,
            hide_index=True,
        )

        st.caption(
            f"Showing up to 20 of {len(accepted_data):,} accepted records."
        )

    else:
        st.info("There are no accepted records to display.")

    # --------------------------------------------------------
    # REJECTED RECORDS
    # --------------------------------------------------------

    st.subheader("Rejected Reviews")

    if not rejected_data.empty:

        st.dataframe(
            rejected_data,
            use_container_width=True,
            hide_index=True,
        )

        rejected_csv = rejected_data.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            label="Download Rejected Records",
            data=rejected_csv,
            file_name="rejected_customer_reviews.csv",
            mime="text/csv",
            use_container_width=True,
            key="download_rejected_records",
        )

    else:
        st.success("No records were rejected.")

    st.caption(
        "Validation results are temporarily stored in the "
        "current Streamlit session. No historical data is modified."
    )


# ============================================================
# 8. STAGE 2: REVIEW CLASSIFICATION
# ============================================================

st.divider()
st.subheader("Stage 2: Review Classification")

accepted_reviews = st.session_state.get("uploaded_reviews")

if accepted_reviews is None or accepted_reviews.empty:

    st.info(
        "Upload and validate a CSV containing accepted reviews first."
    )

else:

    st.write(
        "Use the trained NLP model to classify all accepted reviews "
        "and calculate their estimated prediction confidence."
    )

    if st.button(
        "Classify Accepted Reviews",
        type="primary",
        key="classify_uploaded_reviews",
    ):

        # Clear previous classification and sentiment outputs before
        # attempting a new classification run.
        st.session_state.pop("classified_reviews", None)
        st.session_state.pop("processed_reviews", None)

        try:
            with st.spinner("Classifying uploaded reviews..."):

                model, encoder = get_classification_resources()

                classified_data = classify_reviews(
                    accepted_reviews,
                    model,
                    encoder,
                    batch_size=32,
                )

                st.session_state["classified_reviews"] = classified_data

            st.success("Review classification completed successfully.")

        except Exception as error:
            st.error(f"Classification failed: {error}")

    classified_reviews = st.session_state.get("classified_reviews")

    if classified_reviews is not None and not classified_reviews.empty:

        st.subheader("Classification Results")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Classified Reviews",
                len(classified_reviews),
            )

        with col2:
            st.metric(
                "Categories Identified",
                classified_reviews["category"].nunique(),
            )

        with col3:
            st.metric(
                "Average Estimated Confidence",
                f"{classified_reviews['confidence'].mean():.2%}",
            )

        st.dataframe(
            classified_reviews,
            use_container_width=True,
            hide_index=True,
        )

        classification_csv = classified_reviews.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            label="Download Classified Reviews",
            data=classification_csv,
            file_name="classified_customer_reviews.csv",
            mime="text/csv",
            key="download_classified_reviews",
        )


# ============================================================
# 9. STAGE 3: SENTIMENT ANALYSIS
# ============================================================

st.divider()
st.subheader("Stage 3: Sentiment Analysis")

classified_reviews = st.session_state.get("classified_reviews")

if classified_reviews is None or classified_reviews.empty:

    st.info(
        "Complete Stage 2 classification before running "
        "sentiment analysis."
    )

else:

    st.write(
        """
        Analyse customer sentiment using the star rating and review text.
        Rating-based sentiment is the headline measure, while VADER
        text sentiment provides a secondary measure.
        """
    )

    if st.button(
        "Analyse Review Sentiment",
        type="primary",
        key="analyse_uploaded_sentiment",
    ):

        # Remove previous processed output before recalculating.
        st.session_state.pop("processed_reviews", None)

        try:
            with st.spinner("Analysing customer sentiment..."):

                # Reuse the existing project sentiment implementation.
                sentiment_data = build_sentiment(
                    classified_reviews,
                    include_text=True,
                )

                # Remove any existing sentiment columns before joining
                # the freshly calculated sentiment fields by review_id.
                processed_data = classified_reviews.drop(
                    columns=[
                        "sentiment_rating",
                        "sentiment_text",
                        "sentiment_score",
                    ],
                    errors="ignore",
                ).merge(
                    sentiment_data,
                    on="review_id",
                    how="left",
                    validate="one_to_one",
                )

                # Store the fully processed records in session state.
                st.session_state["processed_reviews"] = processed_data

            st.success(
                "Sentiment analysis completed successfully."
            )

        except Exception as error:
            st.error(f"Sentiment analysis failed: {error}")

    # Retrieve the latest processed records.
    processed_reviews = st.session_state.get("processed_reviews")

    if processed_reviews is not None and not processed_reviews.empty:

        st.subheader("Sentiment Analysis Results")

        # --------------------------------------------------------
        # RATING-BASED SENTIMENT SUMMARY
        # --------------------------------------------------------

        st.markdown("**Rating-Based Sentiment**")

        col1, col2, col3 = st.columns(3)

        with col1:
            positive_count = (
                processed_reviews["sentiment_rating"] == "positive"
            ).sum()

            st.metric(
                "Positive Rating Sentiment",
                int(positive_count),
            )

        with col2:
            neutral_count = (
                processed_reviews["sentiment_rating"] == "neutral"
            ).sum()

            st.metric(
                "Neutral Rating Sentiment",
                int(neutral_count),
            )

        with col3:
            negative_count = (
                processed_reviews["sentiment_rating"] == "negative"
            ).sum()

            st.metric(
                "Negative Rating Sentiment",
                int(negative_count),
            )

        # --------------------------------------------------------
        # TEXT-BASED SENTIMENT SUMMARY
        # --------------------------------------------------------

        st.markdown("**Text-Based Sentiment (VADER)**")

        text_col1, text_col2, text_col3 = st.columns(3)

        with text_col1:
            st.metric(
                "Positive Text Sentiment",
                int((processed_reviews["sentiment_text"] == "positive").sum()),
            )

        with text_col2:
            st.metric(
                "Neutral Text Sentiment",
                int((processed_reviews["sentiment_text"] == "neutral").sum()),
            )

        with text_col3:
            st.metric(
                "Negative Text Sentiment",
                int((processed_reviews["sentiment_text"] == "negative").sum()),
            )

        # --------------------------------------------------------
        # PROCESSED REVIEW RECORDS
        # --------------------------------------------------------

        st.subheader("Processed Review Records")

        st.dataframe(
            processed_reviews,
            use_container_width=True,
            hide_index=True,
        )

        # --------------------------------------------------------
        # DOWNLOAD PROCESSED DATASET
        # --------------------------------------------------------

        processed_csv = processed_reviews.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            label="Download Processed Reviews",
            data=processed_csv,
            file_name="processed_customer_reviews.csv",
            mime="text/csv",
            use_container_width=True,
            key="download_processed_reviews",
        )

        st.caption(
            "The processed dataset contains the validated review fields, "
            "model predictions, estimated confidence, and sentiment fields. "
            "It remains in the current Streamlit session until integrated "
            "with the shared dataset manager."
        )


# ============================================================
# STAGE 4: ADD PROCESSED REVIEWS TO SHARED DATASET
# ============================================================

st.divider()

st.subheader("Stage 4: Add Reviews to Dashboard Dataset")

processed_reviews = st.session_state.get("processed_reviews")

if processed_reviews is None or processed_reviews.empty:

    st.info(
        "Complete Stage 3 sentiment analysis before "
        "adding reviews to the dashboard dataset."
    )

else:

    st.write(
        """
        Add the processed reviews to the shared dataset.
        They will then be available for analysis alongside
        the historical reviews.
        """
    )

    st.caption(
        "This action stores the processed records in your "
        "current Streamlit session. Original historical files "
        "remain unchanged."
    )

    if st.button(
        "Add Processed Reviews to Dashboard Dataset",
        type="primary",
        key="publish_processed_reviews",
    ):

        try:

            result = add_uploaded_reviews(processed_reviews)

            st.success(
                f"{result['added']:,} new reviews added successfully."
            )

            if result["duplicates_skipped"] > 0:
                st.warning(
                    f"{result['duplicates_skipped']:,} duplicate "
                    "review IDs were skipped."
                )

            st.session_state["dataset_mode"] = "Combined Data"

        except Exception as error:

            st.error(
                f"Unable to update the dashboard dataset: {error}"
            )

    # Show the current dataset summary.
    summary = get_dataset_summary()

    st.subheader("Shared Dataset Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Historical Reviews",
        f"{summary['historical']:,}",
    )

    col2.metric(
        "Uploaded Reviews",
        f"{summary['uploaded']:,}",
    )

    col3.metric(
        "Combined Reviews",
        f"{summary['combined']:,}",
    )


