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
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Single Review Classifier | Sauti Insights",
    page_icon="🔍",
    layout="wide",
)

apply_app_style()
render_sidebar()


# ============================================================
# 2. MODEL CONFIGURATION, VALIDATION AND LOADING
# ============================================================

MODEL_PATH = PROJECT_ROOT / "models" / "final_model.joblib"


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
# 3. CLASSIFICATION LOGIC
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
# 4. PAGE HEADER AND MODEL INFORMATION
# ============================================================

st.title("🔍 Single Review Classifier")

st.write(
    """
    Classify an individual customer review to identify the main issue
    or experience expressed by the customer. The classifier uses the
    review text to predict one of the approved customer feedback categories.
    """
)

st.divider()

st.header("Classification Information")

st.write(
    "The classifier uses the existing trained machine learning model "
    "to assign a category to the submitted review."
)

st.caption(f"Approved classification categories: {len(CATEGORIES)}")

with st.expander("View approved classification categories"):
    for category in CATEGORIES:
        st.write(f"- {category}")

if model_load_error is None:
    st.success("Classification model loaded successfully.")
else:
    st.error(
        "The classification model could not be loaded. "
        "Please contact the application administrator."
    )
    st.caption("Check the application logs for technical details.")


# ============================================================
# 5. REVIEW INPUT AND APPLICATION CONTEXT
# ============================================================

st.divider()
st.header("Submit a Customer Review")

st.write(
    """
    Enter the review you want to classify and select the banking
    application associated with it. The application name is retained
    as context; classification is based on review text only.
    """
)

with st.form("single_review_form", clear_on_submit=False):
    selected_app = st.selectbox(
        "Banking Application",
        options=[
            "Equity Mobile",
            "KCB Mobile",
            "MCo-opCash Retail",
            "Other / Not Listed",
        ],
    )

    custom_app = ""
    if selected_app == "Other / Not Listed":
        custom_app = st.text_input(
            "Enter Banking Application Name",
            placeholder="e.g. Another banking application",
        )

    review_text = st.text_area(
        "Customer Review",
        placeholder=(
            "Enter the customer's review here...\n\n"
            "Example: I cannot log in to my account after the latest "
            "application update."
        ),
        height=160,
        max_chars=5000,
    )

    submitted = st.form_submit_button(
        "Classify Review",
        type="primary",
        use_container_width=True,
        disabled=model_load_error is not None,
    )


# A new submission replaces the previous input and invalidates old results.
if submitted:
    application_name = (
        custom_app.strip()
        if selected_app == "Other / Not Listed"
        else selected_app
    )
    cleaned_review = review_text.strip()

    validation_errors = []

    if not application_name:
        validation_errors.append(
            "Please provide the banking application name."
        )

    if not cleaned_review:
        validation_errors.append("Please enter a customer review.")
    elif len(cleaned_review) < 3:
        validation_errors.append(
            "The review must contain at least 3 characters."
        )

    if validation_errors:
        st.session_state.pop("classifier_input", None)
        st.session_state.pop("classifier_results", None)
        st.session_state.pop("classified_input", None)

        for error in validation_errors:
            st.error(error)
    else:
        new_input = {
            "app_name": application_name,
            "review_text": cleaned_review,
        }

        st.session_state["classifier_input"] = new_input
        st.session_state.pop("classifier_results", None)
        st.session_state.pop("classified_input", None)


# ============================================================
# 6. CLASSIFICATION EXECUTION AND RESULTS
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

    # Render results only when inference completed successfully.
    if "classifier_results" in st.session_state:
        results = st.session_state["classifier_results"]

        st.divider()
        st.header("Classification Results")

        st.caption(f"Application: {submitted_review['app_name']}")

        with st.expander("View Submitted Review"):
            st.write(submitted_review["review_text"])

        predicted_category = results["predicted_category"]
        predicted_probability = results["probabilities"][predicted_category]

        st.subheader("Predicted Customer Feedback Category")
        st.success(predicted_category.replace("_", " ").title())

        st.metric(
            label="Estimated Model Probability",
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

        st.subheader("Category Probability Breakdown")

        st.bar_chart(
            probability_df.set_index("Category")["Probability"],
            x_label="Category",
            y_label="Estimated probability",
        )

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
# 7. FOOTER
# ============================================================

st.divider()

st.caption(
    "Sauti Insights | Kenyan Digital Banking Customer Voice Intelligence"
)


