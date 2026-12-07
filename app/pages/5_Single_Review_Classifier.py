"""
Sauti Insights - Single Review Classifier

Classifies an individual customer review using the existing trained
customer feedback classification model.
"""

from pathlib import Path
import sys

import joblib
import pandas as pd
import streamlit as st
from sentence_transformers import SentenceTransformer

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.utils.ui import apply_app_style, render_sidebar
from src.deployment.schema import CATEGORIES


# ============================================================
# 1. PAGE CONFIGURATION AND SHARED UI
# ============================================================

PAGE_TITLE = "Single Review Classifier | Sauti Insights"
MODEL_PATH = PROJECT_ROOT / "models" / "final_model.joblib"
LOGO_PATH = PROJECT_ROOT / "app" / "assets" / "streamlitlogo.png"

st.set_page_config(
    page_title="Sauti Insights | Single Review Classifier",
    page_icon=str(LOGO_PATH) if LOGO_PATH.exists() else "📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_app_style()
render_sidebar()


# ============================================================
# 2. PAGE-SPECIFIC STYLING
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
        margin-bottom: 16px;
    }
    .info-panel {
        background: #F3F7FB;
        border: 1px solid #E5EAF0;
        border-radius: 12px;
        padding: 16px 18px;
    }
    .info-panel-title {
        color: #0B2F59;
        font-size: 14px;
        font-weight: 700;
        margin-bottom: 6px;
    }
    .info-panel-text {
        color: #64748B;
        font-size: 13px;
        line-height: 1.6;
        margin: 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Re-apply shared theme styles after page-specific CSS so active theme wins.
apply_app_style()  # Re-apply theme after local page styles



# ============================================================
# 3. MODEL VALIDATION AND LOADING
# ============================================================

def validate_model_artifact(model_artifact):
    """Validate the saved model artifact and its approved categories."""

    if not isinstance(model_artifact, dict):
        raise TypeError("The saved model artifact must be a dictionary.")

    required_keys = {"model", "labels", "name", "encoder"}
    missing_keys = required_keys.difference(model_artifact)

    if missing_keys:
        raise ValueError(
            f"Model artifact is missing required keys: {sorted(missing_keys)}"
        )

    model = model_artifact["model"]
    labels = model_artifact["labels"]
    encoder_name = model_artifact["encoder"]

    if not hasattr(model, "predict") or not hasattr(model, "predict_proba"):
        raise ValueError(
            "The saved model must support predict() and predict_proba()."
        )

    if not hasattr(model, "n_features_in_") or not hasattr(model, "classes_"):
        raise ValueError(
            "The saved model is missing its expected feature or class metadata."
        )

    if not isinstance(labels, (list, tuple)) or not labels:
        raise ValueError("The model artifact contains invalid category labels.")

    if not isinstance(encoder_name, str) or not encoder_name.strip():
        raise ValueError("The model artifact contains an invalid encoder name.")

    if set(model.classes_) != set(labels):
        raise ValueError(
            "The model classes do not match the labels in the model artifact."
        )

    if set(labels) != set(CATEGORIES):
        raise ValueError(
            "The model categories do not match the approved project categories."
        )

    return True


@st.cache_resource(show_spinner="Loading classification model...")
def load_classification_model():
    """Load and validate the trained classification model once."""

    if not MODEL_PATH.is_file():
        raise FileNotFoundError(
            f"Classification model not found at: {MODEL_PATH}"
        )

    artifact = joblib.load(MODEL_PATH)
    validate_model_artifact(artifact)
    return artifact


@st.cache_resource(show_spinner="Loading text encoder...")
def load_text_encoder(encoder_name):
    """Load and cache the pretrained Sentence Transformer."""

    return SentenceTransformer(encoder_name)


try:
    model_artifact = load_classification_model()
    model_load_error = None
except Exception as exc:
    model_artifact = None
    model_load_error = exc


# ============================================================
# 4. CLASSIFICATION LOGIC
# ============================================================

def classify_review(review_text, model_artifact, encoder):
    """
    Encode a review and predict its category.

    The banking application name is context only. The trained model
    receives the review text embedding, not the application name.
    """

    if not isinstance(review_text, str) or not review_text.strip():
        raise ValueError("Review text cannot be empty.")

    model = model_artifact["model"]

    embeddings = encoder.encode(
        [review_text.strip()],
        convert_to_numpy=True,
        show_progress_bar=False,
    )

    if embeddings.ndim != 2 or embeddings.shape[0] != 1:
        raise ValueError(
            "The text encoder returned an unexpected embedding shape."
        )

    if embeddings.shape[1] != model.n_features_in_:
        raise ValueError(
            f"Embedding dimension mismatch. Expected "
            f"{model.n_features_in_}, received {embeddings.shape[1]}."
        )

    prediction = model.predict(embeddings)[0]
    probabilities = model.predict_proba(embeddings)[0]

    if len(probabilities) != len(model.classes_):
        raise ValueError(
            "The model returned a probability count that does not match "
            "its trained classes."
        )

    probability_results = {
        str(category): float(probability)
        for category, probability in zip(model.classes_, probabilities)
    }

    if any(
        not 0.0 <= probability <= 1.0
        for probability in probability_results.values()
    ):
        raise ValueError("The model returned invalid probability values.")

    if abs(sum(probability_results.values()) - 1.0) > 1e-5:
        raise ValueError("The model probabilities do not sum to one.")

    if str(prediction) not in probability_results:
        raise ValueError(
            "The predicted category is missing from the probability results."
        )

    return {
        "predicted_category": str(prediction),
        "probabilities": probability_results,
    }


# ============================================================
# 5. PAGE HEADER
# ============================================================

st.html(
    """
    <div class="page-header">
        <div class="page-eyebrow">
            CUSTOMER FEEDBACK CLASSIFICATION
        </div>
        <h1 class="page-title">
            Single Review Classifier
        </h1>
        <p class="page-description">
            Analyse an individual banking review and identify the main
            customer feedback category using the trained classification model.
        </p>
    </div>
    """
)


# ============================================================
# 6. REVIEW INPUT
# ============================================================

if model_load_error is not None:
    st.error(
        "The classification model is currently unavailable. "
        "Please contact the application administrator."
    )
    st.caption(
        "Classification cannot proceed until the model is available. "
        "Check the application logs for the technical details."
    )

st.markdown(
    '<div class="section-heading">Classify a Customer Review</div>',
    unsafe_allow_html=True,
)
st.markdown(
    """
    <div class="section-description">
        Enter the customer's feedback below to identify the issue
        or experience being reported.
    </div>
    """,
    unsafe_allow_html=True,
)



st.divider()

st.markdown(
    '<div class="section-heading">Classify a Customer Review</div>',
    unsafe_allow_html=True,
)
st.markdown(
    """
    <div class="section-description">
        Select the banking application and enter the review exactly as
        the customer wrote it. You can classify one review at a time.
    </div>
    """,
    unsafe_allow_html=True,
)

with st.form("single_review_form", clear_on_submit=False):
    review_text = st.text_area(
        "Customer review",
        placeholder=(
            "Enter the customer's review here...\n\n"
            "Example: I cannot log in to my account after the latest "
            "application update."
        ),
        height=170,
        max_chars=5000,
        help="Enter the review text only. Maximum length: 5,000 characters.",
    )

    submitted = st.form_submit_button(
        "Classify Review",
        type="primary",
        use_container_width=True,
        disabled=model_load_error is not None,
    )


# A new submission replaces the previous input and invalidates old results.
if submitted:
    cleaned_review = review_text.strip()

    validation_errors = []

    if not cleaned_review:
        validation_errors.append("Please enter a customer review.")
    elif len(cleaned_review) < 3:
        validation_errors.append(
            "The review must contain at least 3 characters."
        )

    if validation_errors:
        for key in (
            "classifier_input",
            "classifier_results",
            "classified_input",
        ):
            st.session_state.pop(key, None)

        for error in validation_errors:
            st.error(error)
    else:
        new_input = {
            "review_text": cleaned_review,
        }

        st.session_state["classifier_input"] = new_input
        st.session_state.pop("classifier_results", None)
        st.session_state.pop("classified_input", None)


# ============================================================
# 7. CLASSIFICATION EXECUTION AND RESULTS
# ============================================================

if (
    model_artifact is not None
    and "classifier_input" in st.session_state
):
    submitted_review = st.session_state["classifier_input"]

    # Run inference only when a new review has been submitted.
    if (
        st.session_state.get("classified_input") != submitted_review
        or "classifier_results" not in st.session_state
    ):
        try:
            with st.spinner("Analysing customer review..."):
                encoder = load_text_encoder(model_artifact["encoder"])

                results = classify_review(
                    review_text=submitted_review["review_text"],
                    model_artifact=model_artifact,
                    encoder=encoder,
                )

            st.session_state["classifier_results"] = results
            st.session_state["classified_input"] = submitted_review.copy()

        except Exception as exc:
            st.session_state.pop("classifier_results", None)
            st.session_state.pop("classified_input", None)

            st.error(
                "We couldn't classify this review. "
                "Please try again or contact the application administrator."
            )
            st.caption(
                "If the problem continues, check the application logs "
                "for the technical error."
            )
            print(f"Single Review Classifier Error: {exc}")

    if "classifier_results" in st.session_state:
        results = st.session_state["classifier_results"]

        st.divider()

        st.markdown(
            '<div class="section-heading">Classification results</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <div class="section-description">
                The model's predicted category and estimated probabilities
                for the submitted review are shown below.
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.expander("View submitted review"):
            st.write(submitted_review["review_text"])

        predicted_category = results["predicted_category"]
        predicted_probability = results["probabilities"][predicted_category]
        display_category = predicted_category.replace("_", " ").title()

        result_col1, result_col2 = st.columns([1.4, 1])

        with result_col1:
            st.markdown("**Predicted customer feedback category**")
            st.success(display_category)

        with result_col2:
            st.metric(
                label="Estimated model probability",
                value=f"{predicted_probability:.2%}",
            )

        probability_df = pd.DataFrame(
            [
                {
                    "Category": category.replace("_", " ").title(),
                    "Probability": probability,
                }
                for category, probability in results["probabilities"].items()
            ]
        ).sort_values("Probability", ascending=False)

        st.markdown("**Category probability breakdown**")

        chart_col, table_col = st.columns([1.35, 1])

        with chart_col:
            st.bar_chart(
                probability_df.set_index("Category")["Probability"],
                x_label="Category",
                y_label="Estimated probability",
            )

        with table_col:
            display_df = probability_df.copy()
            display_df["Probability"] = display_df["Probability"].map(
                lambda value: f"{value:.2%}"
            )

            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True,
            )

        st.info(
            "These values are the model's estimated class probabilities. "
            "They are not calibrated guarantees of correctness or a measure "
            "of independently evaluated model accuracy."
        )

        st.divider()

        if st.button(
            "Classify Another Review",
            type="primary",
            use_container_width=True,
        ):
            for key in (
                "classifier_input",
                "classifier_results",
                "classified_input",
            ):
                st.session_state.pop(key, None)

            st.rerun()


# ============================================================
# 8. FOOTER
# ============================================================

st.divider()

st.caption(
    "Sauti Insights | Kenyan Digital Banking Customer Voice Intelligence"
)



