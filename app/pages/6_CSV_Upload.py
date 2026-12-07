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
    APP_NAMES,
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

LOGO_PATH = PROJECT_ROOT / "app" / "assets" / "streamlitlogo.png"

# ==================================================
# 2. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Sauti Insights | CSV Upload",
    page_icon=str(LOGO_PATH) if LOGO_PATH.exists() else "📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_app_style()
render_sidebar()



# ============================================================
# 3. PAGE-SPECIFIC STYLING
# ============================================================

st.markdown(
    """
    <style>
    .page-header {
        background: linear-gradient(
            115deg,
            #0B2F59 0%,
            #104B70 65%,
            #087F91 100%
        );
        padding: 24px 28px;
        border-radius: 16px;
        margin-bottom: 22px;
    }
    .page-eyebrow {
        color: #5DE0C0;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1.3px;
        margin-bottom: 8px;
    }
    .page-title {
        color: #FFFFFF;
        font-size: 28px;
        font-weight: 750;
        margin: 0 0 8px 0;
    }
    .page-description {
        color: #DCEAF5;
        font-size: 14px;
        line-height: 1.6;
        margin: 0;
        max-width: 800px;
    }
    .section-heading {
        color: #0B2F59;
        font-size: 19px;
        font-weight: 700;
        margin-bottom: 4px;
    }
    .section-description {
        color: #718096;
        font-size: 13px;
        line-height: 1.6;
        margin-bottom: 14px;
    }
    .upload-subheading {
        color: #0B2F59;
        font-size: 18px;
        font-weight: 700;
        line-height: 1.3;
        margin: 0 0 12px 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Re-apply shared theme styles after page-specific CSS so active theme wins.
apply_app_style()  # Re-apply theme after local page styles





# ============================================================
# 4. PAGE HEADER
# ============================================================

st.html(
    """
    <div class="page-header">
        <div class="page-eyebrow">
            CUSTOMER FEEDBACK DATA MANAGEMENT
        </div>
        <h1 class="page-title">
            CSV Upload
        </h1>
        <p class="page-description">
            Upload customer reviews, validate the records, generate
            category predictions and analyse customer sentiment.
        </p>
    </div>
    """
)



# ============================================================
# 5. EXPLAIN THE WORKFLOW BEFORE THE USER STARTS
# ============================================================

st.markdown("### How the upload process works")
st.caption(
    "Your file moves through five steps. Each step prepares the reviews "
    "for the next one, and nothing is added to the dashboards until you publish."
)

st.html(
    """
    <style>
    .workflow-grid {
        display: grid;
        grid-template-columns: repeat(5, minmax(0, 1fr));
        gap: 10px;
        margin: 10px 0 8px 0;
    }
    .workflow-step {
        background: #F3F7FB;
        border: 1px solid #E5EAF0;
        border-radius: 12px;
        padding: 13px 12px;
        min-height: 132px;
    }
    .workflow-number {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 25px;
        height: 25px;
        border-radius: 50%;
        background: #DDF7F1;
        color: #087D68;
        font-size: 14px;
        font-weight: 800;
        margin-bottom: 9px;
    }
    .workflow-title {
        color: #0B2F59;
        font-size: 16px;
        font-weight: 750;
        margin-bottom: 5px;
    }
    .workflow-copy {
        color: #64748B;
        font-size: 13px;
        line-height: 1.5;
    }
    .workflow-note {
        background: #EAF7F5;
        border-left: 3px solid #08B99C;
        border-radius: 7px;
        padding: 10px 13px;
        color: #245B58;
        font-size: 14px;
        line-height: 1.5;
        margin: 10px 0 20px 0;
    }
    @media (max-width: 850px) {
        .workflow-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }
    @media (max-width: 520px) {
        .workflow-grid { grid-template-columns: 1fr; }
        .workflow-step { min-height: auto; }
    }
    </style>
    <div class="workflow-grid">
        <div class="workflow-step">
            <div class="workflow-number">1</div>
            <div class="workflow-title">Upload your CSV</div>
            <div class="workflow-copy">Choose the file containing the customer reviews you want to process.</div>
        </div>
        <div class="workflow-step">
            <div class="workflow-number">2</div>
            <div class="workflow-title">Validate the data</div>
            <div class="workflow-copy">Check the file, separate accepted reviews and identify records that need correction.</div>
        </div>
        <div class="workflow-step">
            <div class="workflow-number">3</div>
            <div class="workflow-title">Classify reviews</div>
            <div class="workflow-copy">Use the trained NLP model to predict the issue category for each accepted review.</div>
        </div>
        <div class="workflow-step">
            <div class="workflow-number">4</div>
            <div class="workflow-title">Analyse sentiment</div>
            <div class="workflow-copy">Calculate rating-based and text-based sentiment for the classified reviews.</div>
        </div>
        <div class="workflow-step">
            <div class="workflow-number">5</div>
            <div class="workflow-title">Publish to dashboards</div>
            <div class="workflow-copy">Add the processed reviews to the shared dataset used by dashboard pages.</div>
        </div>
    </div>
    <div class="workflow-note">
        <strong>Good to know:</strong> Validation, classification and sentiment analysis prepare your data. 
        <strong>Publish to Dashboards</strong> is the only step that adds the processed reviews to the dashboard dataset. 
        Rejected records are not included.
    </div>
    """
)


# ============================================================
# 6. TAB-BASED UPLOAD WORKFLOW
# ============================================================

WORKFLOW_STEPS = [
    "1. Upload CSV",
    "2. Validate Data",
    "3. Classify Reviews",
    "4. Analyse Sentiment",
    "5. Publish to Dashboards",
]

if "upload_workflow_step" not in st.session_state:
    st.session_state["upload_workflow_step"] = WORKFLOW_STEPS[0]

# Keep workflow state separate from Streamlit widget keys.
active_step = st.session_state["upload_workflow_step"]
active_index = WORKFLOW_STEPS.index(active_step)
st.caption(f"Step {active_index + 1} of {len(WORKFLOW_STEPS)}")
st.progress((active_index + 1) / len(WORKFLOW_STEPS))

def render_step_navigation(current_step, can_continue=True):
    """Show Back and Next controls without mutating a widget-owned state key."""
    current_index = WORKFLOW_STEPS.index(current_step)
    back_col, next_col = st.columns(2)

    with back_col:
        if current_index > 0:
            if st.button(
                "← Back",
                use_container_width=True,
                key=f"back_step_{current_index}",
            ):
                st.session_state["upload_workflow_step"] = WORKFLOW_STEPS[current_index - 1]
                st.rerun()

    with next_col:
        if current_index < len(WORKFLOW_STEPS) - 1:
            if st.button(
                "Next →",
                type="primary",
                use_container_width=True,
                key=f"next_step_{current_index}",
                disabled=not can_continue,
            ):
                st.session_state["upload_workflow_step"] = WORKFLOW_STEPS[current_index + 1]
                st.rerun()



# ============================================================
# TAB 1: UPLOAD CSV
# ============================================================

if active_step == "1. Upload CSV":
    st.markdown('<div class="upload-subheading">Step 1: Upload your CSV</div>', unsafe_allow_html=True)
    st.info("Download a sample or choose a CSV file. Select Next to validate it and continue.")

    st.markdown('<div class="section-heading">Select your customer reviews file</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-description">Choose a CSV file to begin. You can review the file requirements before uploading.</div>',
        unsafe_allow_html=True,
    )

    with st.expander("View CSV format and upload requirements"):
        st.write("Your CSV file must contain the following columns:")
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Required columns**")
            for column in UPLOAD_REQUIRED_COLUMNS:
                st.markdown(f"- `{column}`")

        with col2:
            st.markdown("**Optional columns**")
            for column in UPLOAD_OPTIONAL_COLUMNS:
                st.markdown(f"- `{column}`")

        st.markdown("**Supported applications**")
        st.markdown("- Equity Mobile\n- KCB Mobile\n- MCo-opCash Retail")
        st.caption(
            "Ratings must be between 1 and 5. Review text must not exceed "
            "2,000 characters. Emails and Kenyan phone numbers are masked "
            "during validation."
        )
        st.caption(
            "Column names are case-insensitive. Extra CSV columns are ignored "
            "by the shared upload validator."
        )
        st.caption(
            "Raw Google Play exports are accepted as they are: content, score, at, appId "
            "and reviewId are renamed automatically, and user names and photos are dropped."
        )

    # Downloadable examples help users understand the expected CSV format.
    st.markdown('<div class="upload-subheading">Download sample datasets</div>', unsafe_allow_html=True)
    st.write(
        "Try Sauti Insights with the examples below. Download a sample, then "
        "select the downloaded CSV in the uploader."
    )

    sample_dir = PROJECT_ROOT / "app" / "assets" / "sample_data"
    valid_sample = sample_dir / "sauti_sample_valid_reviews.csv"
    mixed_sample = sample_dir / "sauti_sample_mixed_quality_reviews.csv"

    sample_col1, sample_col2 = st.columns(2)
    with sample_col1:
        st.markdown("**Valid sample — 30 reviews**")
        st.caption("A clean dataset for testing a successful upload and validation.")
        if valid_sample.exists():
            st.download_button(
                "Download valid sample CSV",
                data=valid_sample.read_bytes(),
                file_name=valid_sample.name,
                mime="text/csv",
                use_container_width=True,
                key="download_valid_sample",
            )
        else:
            st.warning("Sample file missing. Add it to app/assets/sample_data/.")

    with sample_col2:
        st.markdown("**Mixed-quality sample — 30 reviews**")
        st.caption("Includes five deliberate data-quality issues to test validation.")
        if mixed_sample.exists():
            st.download_button(
                "Download mixed-quality sample CSV",
                data=mixed_sample.read_bytes(),
                file_name=mixed_sample.name,
                mime="text/csv",
                use_container_width=True,
                key="download_mixed_sample",
            )
        else:
            st.warning("Sample file missing. Add it to app/assets/sample_data/.")

    st.divider()

    uploaded_file = st.file_uploader(
        "Choose a customer reviews CSV file",
        type=["csv"],
        help="Select a .csv file. Required columns are listed in the requirements above.",
        key="customer_reviews_csv",
    )

    if uploaded_file is not None:
        st.success(f"File selected: {uploaded_file.name}")
        st.info(
            "Select the app if your file does not contain an app column. Click **Next** "
            "to validate this file and move to the validation stage."
        )

        app_choice = st.selectbox(
            "Which app are these reviews for? (only used if the file has no app column)",
            ["Use the app column in the file", *APP_NAMES],
            key="csv_default_app",
        )
        default_app = None if app_choice.startswith("Use the app") else app_choice

        if st.button(
            "Next →",
            type="primary",
            use_container_width=True,
            key="validate_and_continue_csv",
            help="Validate the uploaded CSV and continue to the validation results.",
        ):
            # Clear previous results so they cannot be mistaken for this upload.
            st.session_state.pop("uploaded_reviews", None)
            st.session_state.pop("uploaded_rejections", None)
            st.session_state.pop("uploaded_filename", None)
            st.session_state.pop("classified_reviews", None)
            st.session_state.pop("processed_reviews", None)
            st.session_state.pop("reviews_published", None)

            try:
                with st.spinner("Reading and validating your CSV file..."):
                    file_bytes = uploaded_file.getvalue()
                    if not file_bytes:
                        raise ValueError("The uploaded CSV file is empty.")

                    raw_data = pd.read_csv(
                        BytesIO(file_bytes),
                        encoding="utf-8-sig",
                    )
                    if raw_data.empty:
                        raise ValueError("The CSV file does not contain any review records.")

                    accepted_data, rejected_data = validate_upload(raw_data, default_app=default_app)
                    st.session_state["uploaded_reviews"] = accepted_data
                    st.session_state["uploaded_rejections"] = rejected_data
                    st.session_state["uploaded_filename"] = uploaded_file.name

                renamed = accepted_data.attrs.get("column_mapping", [])
                if renamed:
                    st.info(
                        "Columns matched automatically: "
                        + ", ".join(f"`{m['from']}` → `{m['to']}`" for m in renamed)
                    )
                if accepted_data.empty:
                    st.warning("No records passed validation. Review the rejected records before continuing.")
                else:
                    st.session_state["upload_workflow_step"] = WORKFLOW_STEPS[1]
                    st.rerun()
            except UnicodeDecodeError:
                st.error("Unable to read the CSV encoding. Please save the file using UTF-8 encoding.")
            except pd.errors.ParserError:
                st.error("The CSV file could not be parsed. Check its delimiters and formatting.")
            except ValueError as error:
                st.error(str(error))
            except Exception as error:
                st.error("CSV validation could not be completed.")
                st.exception(error)
    else:
        st.caption("No file selected yet. Upload a CSV file to get started.")


    # The upload step's single Next button performs validation and advances.


# ============================================================
# TAB 2: VALIDATION RESULTS
# ============================================================

if active_step == "2. Validate Data":
    st.markdown('<div class="upload-subheading">Step 2: Validate your data</div>', unsafe_allow_html=True)
    st.info("Review accepted and rejected records. Only accepted records can proceed to classification.")
    st.caption("Want to use a different file? Select **Back** to return to Upload CSV, choose another file, and validate it.")

    st.markdown('<div class="section-heading">Review validation results</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-description">See how many records passed validation, inspect rejected rows and download them for correction.</div>',
        unsafe_allow_html=True,
    )

    if "uploaded_reviews" not in st.session_state:
        st.info("No validation results yet. return to the **Upload CSV** step, select a file and click **Validate uploaded file**.")
    else:
        accepted_data = st.session_state["uploaded_reviews"]
        rejected_data = st.session_state["uploaded_rejections"]
        total_records = len(accepted_data) + len(rejected_data)

        st.caption(f"Validated file: {st.session_state['uploaded_filename']}")
        metric1, metric2, metric3 = st.columns(3)
        metric1.metric("Total records", f"{total_records:,}")
        metric2.metric("Accepted records", f"{len(accepted_data):,}")
        metric3.metric("Rejected records", f"{len(rejected_data):,}")

        if not accepted_data.empty:
            st.success(f"{len(accepted_data):,} records passed validation and are ready for classification.")
        if not rejected_data.empty:
            st.warning(f"{len(rejected_data):,} records did not pass validation. Review the rejection details below.")
        if accepted_data.empty:
            st.error("No valid records were found. Correct the CSV and upload it again.")

        with st.expander(f"Preview accepted reviews ({len(accepted_data):,})", expanded=not accepted_data.empty):
            if not accepted_data.empty:
                st.dataframe(accepted_data.head(20), use_container_width=True, hide_index=True)
                st.caption(f"Showing up to 20 of {len(accepted_data):,} accepted records.")
            else:
                st.info("There are no accepted records to display.")

        with st.expander(f"Review rejected records ({len(rejected_data):,})", expanded=not rejected_data.empty):
            if not rejected_data.empty:
                st.dataframe(rejected_data, use_container_width=True, hide_index=True)
                rejected_csv = rejected_data.to_csv(index=False).encode("utf-8-sig")
                st.download_button(
                    label="Download rejected rows (CSV)",
                    data=rejected_csv,
                    file_name="rejected_customer_reviews.csv",
                    mime="text/csv",
                    use_container_width=True,
                    key="download_rejected_records",
                    help="Download rejected rows so you can correct them and upload the file again.",
                )
            else:
                st.success("No records were rejected.")

        st.caption("Validation only prepares records for processing. It does not add anything to the dashboards.")


    render_step_navigation(
        "2. Validate Data",
        can_continue=(
            "uploaded_reviews" in st.session_state
            and not st.session_state["uploaded_reviews"].empty
        ),
    )


# ============================================================
# TAB 3: REVIEW CLASSIFICATION
# ============================================================

if active_step == "3. Classify Reviews":
    st.markdown('<div class="upload-subheading">Step 3: Classify reviews</div>', unsafe_allow_html=True)
    st.info("Run the trained NLP model to assign an issue category to each accepted review.")

    st.markdown('<div class="section-heading">Generate review categories</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-description">The trained NLP model predicts the issue category for each accepted review.</div>',
        unsafe_allow_html=True,
    )

    accepted_reviews = st.session_state.get("uploaded_reviews")
    if accepted_reviews is None or accepted_reviews.empty:
        st.info("First upload a CSV and validate it. Only accepted reviews can be classified.")
    else:
        st.caption(f"{len(accepted_reviews):,} accepted reviews are ready for classification.")
        if st.button(
            "Run review classification",
            type="primary",
            use_container_width=True,
            key="classify_uploaded_reviews",
            help="Run the trained NLP model on all accepted reviews and calculate prediction confidence.",
        ):
            st.session_state.pop("classified_reviews", None)
            st.session_state.pop("processed_reviews", None)
            st.session_state.pop("reviews_published", None)
            try:
                with st.spinner("Classifying uploaded reviews..."):
                    model, encoder = get_classification_resources()
                    classified_data = classify_reviews(accepted_reviews, model, encoder, batch_size=32)
                    st.session_state["classified_reviews"] = classified_data
                st.success("Classification is complete. You can now analyse sentiment.")
            except Exception as error:
                st.error(f"Classification failed: {error}")

        classified_reviews = st.session_state.get("classified_reviews")
        if classified_reviews is not None and not classified_reviews.empty:
            st.markdown("**Classification summary**")
            col1, col2, col3 = st.columns(3)
            col1.metric("Classified reviews", f"{len(classified_reviews):,}")
            col2.metric("Categories identified", classified_reviews["category"].nunique())
            col3.metric("Average prediction confidence", f"{classified_reviews['confidence'].mean():.2%}")
            with st.expander("Preview classified reviews", expanded=True):
                st.dataframe(classified_reviews, use_container_width=True, hide_index=True)
            classification_csv = classified_reviews.to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                label="Download classified reviews (CSV)",
                data=classification_csv,
                file_name="classified_customer_reviews.csv",
                mime="text/csv",
                key="download_classified_reviews",
            )


    render_step_navigation(
        "3. Classify Reviews",
        can_continue=(
            "classified_reviews" in st.session_state
            and not st.session_state["classified_reviews"].empty
        ),
    )


# ============================================================
# TAB 4: SENTIMENT ANALYSIS
# ============================================================

if active_step == "4. Analyse Sentiment":
    st.markdown('<div class="upload-subheading">Step 4: Analyse sentiment</div>', unsafe_allow_html=True)
    st.info("Calculate rating-based and text-based sentiment for the classified reviews.")

    st.markdown('<div class="section-heading">Analyse customer sentiment</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-description">Calculate sentiment from star ratings and review text, then inspect or download the processed records.</div>',
        unsafe_allow_html=True,
    )

    classified_reviews = st.session_state.get("classified_reviews")
    if classified_reviews is None or classified_reviews.empty:
        st.info("Complete review classification before running sentiment analysis.")
    else:
        st.caption(f"{len(classified_reviews):,} classified reviews are ready for sentiment analysis.")
        if st.button(
            "Run sentiment analysis",
            type="primary",
            use_container_width=True,
            key="analyse_uploaded_sentiment",
            help="Calculate rating-based sentiment and VADER text sentiment for the classified reviews.",
        ):
            st.session_state.pop("processed_reviews", None)
            st.session_state.pop("reviews_published", None)
            try:
                with st.spinner("Analysing customer sentiment..."):
                    sentiment_data = build_sentiment(classified_reviews, include_text=True)
                    processed_data = classified_reviews.drop(
                        columns=["sentiment_rating", "sentiment_text", "sentiment_score"],
                        errors="ignore",
                    ).merge(
                        sentiment_data,
                        on="review_id",
                        how="left",
                        validate="one_to_one",
                    )
                    st.session_state["processed_reviews"] = processed_data
                st.success("Sentiment analysis is complete. Review the results below or continue to Publish to Dashboards.")
            except Exception as error:
                st.error(f"Sentiment analysis failed: {error}")

        processed_reviews = st.session_state.get("processed_reviews")
        if processed_reviews is not None and not processed_reviews.empty:
            st.markdown("**Rating-based sentiment**")
            col1, col2, col3 = st.columns(3)
            col1.metric("Positive", int((processed_reviews["sentiment_rating"] == "positive").sum()))
            col2.metric("Neutral", int((processed_reviews["sentiment_rating"] == "neutral").sum()))
            col3.metric("Negative", int((processed_reviews["sentiment_rating"] == "negative").sum()))

            st.markdown("**Text-based sentiment (VADER)**")
            text_col1, text_col2, text_col3 = st.columns(3)
            text_col1.metric("Positive", int((processed_reviews["sentiment_text"] == "positive").sum()))
            text_col2.metric("Neutral", int((processed_reviews["sentiment_text"] == "neutral").sum()))
            text_col3.metric("Negative", int((processed_reviews["sentiment_text"] == "negative").sum()))

            with st.expander("Preview processed review records", expanded=True):
                st.dataframe(processed_reviews, use_container_width=True, hide_index=True)
            processed_csv = processed_reviews.to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                label="Download processed reviews (CSV)",
                data=processed_csv,
                file_name="processed_customer_reviews.csv",
                mime="text/csv",
                use_container_width=True,
                key="download_processed_reviews",
            )
            st.caption("These records now contain validation-approved fields, predicted categories, confidence scores and sentiment results. They have not yet been added to the dashboards.")


    render_step_navigation(
        "4. Analyse Sentiment",
        can_continue=(
            "processed_reviews" in st.session_state
            and not st.session_state["processed_reviews"].empty
        ),
    )


# ============================================================
# TAB 5: PUBLISH TO DASHBOARDS
# ============================================================

if active_step == "5. Publish to Dashboards":
    st.markdown('<div class="upload-subheading">Step 5: Publish to dashboards</div>', unsafe_allow_html=True)
    st.info("Review the processed records and publish them to the shared dashboard dataset.")

    st.markdown('<div class="section-heading">Add processed reviews to dashboards</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-description">Publish the completed review records so they can be included in Sauti Insights dashboard analysis.</div>',
        unsafe_allow_html=True,
    )

    processed_reviews = st.session_state.get("processed_reviews")
    if processed_reviews is None or processed_reviews.empty:
        st.info("Complete validation, classification and sentiment analysis before publishing reviews to the dashboards.")
    else:
        st.metric("Processed reviews ready to publish", f"{len(processed_reviews):,}")
        st.warning(
            "This is the final step. Publishing makes these processed reviews available "
            "to the dashboard dataset. It does not overwrite the historical source files."
        )

        if st.session_state.get("reviews_published"):
            publish_result = st.session_state["reviews_published"]
            st.success(
                f"Publish completed: {publish_result['added']:,} new reviews added to the dashboard dataset."
            )
            if publish_result["duplicates_skipped"]:
                st.info(f"{publish_result['duplicates_skipped']:,} duplicate review IDs were skipped.")
        else:
            if st.button(
                "Publish processed reviews to dashboards",
                type="primary",
                use_container_width=True,
                key="publish_processed_reviews",
                help="Add the processed reviews to the shared dataset used by the dashboard pages.",
            ):
                try:
                    result = add_uploaded_reviews(processed_reviews)
                    st.session_state["reviews_published"] = result
                    st.session_state["dataset_mode"] = "New Uploaded Reviews"
                    st.success(
                        f"Publish completed: {result['added']:,} new reviews added to the dashboard dataset."
                    )
                    if result["duplicates_skipped"]:
                        st.info(
                            f"{result['duplicates_skipped']:,} duplicate review IDs were skipped."
                        )
                except Exception as error:
                    st.error(f"Unable to update the dashboard dataset: {error}")

    summary = get_dataset_summary()
    st.divider()
    st.markdown("**Current dashboard dataset**")
    col1, col2 = st.columns(2)
    col1.metric("Historical reviews", f"{summary['historical']:,}")
    col2.metric("Uploaded reviews", f"{summary['uploaded']:,}")
    st.caption("The uploaded count reflects records currently held by the shared dataset manager.")


    # Final step: publishing is the final action; no further navigation button.


# ============================================================
# 12. FOOTER
# ============================================================

st.divider()
st.caption(
    "Sauti Insights | Kenyan Digital Banking Customer Voice Intelligence"
)

