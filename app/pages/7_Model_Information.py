"""Sauti Insights - Model Information and technical documentation."""

from pathlib import Path
import json
import sys

import pandas as pd
import streamlit as st


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.utils.ui import apply_app_style, render_sidebar

PAGE_TITLE = "Sauti Insights | Model Information"
METRICS_PATH = PROJECT_ROOT / "data" / "deployment" / "model_metrics.json"
LOGO_PATH = PROJECT_ROOT / "app" / "assets" / "streamlitlogo.png"


st.set_page_config(
    page_title=PAGE_TITLE,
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
        text-transform: uppercase;
    }
    .page-title {
        color: #FFFFFF;
        font-size: 28px;
        font-weight: 750;
        line-height: 1.25;
        margin: 0 0 8px 0;
    }
    .page-description {
        color: #DCEAF5;
        font-size: 14px;
        line-height: 1.6;
        margin: 0;
        max-width: 800px;
    }
    .model-signature {
        border-left: 4px solid #08B99C;
        background: #F3F7FB;
        padding: 15px 18px;
        border-radius: 0 10px 10px 0;
        margin: 14px 0 20px 0;
    }
    .signature-label {
        color: #718096;
        font-size: 10px;
        font-weight: 800;
        letter-spacing: 1.2px;
        text-transform: uppercase;
        margin-bottom: 5px;
    }
    .signature-value {
        color: #0B2F59;
        font-size: 17px;
        font-weight: 750;
        line-height: 1.5;
    }
    .doc-note {
        color: #64748B;
        font-size: 12px;
        line-height: 1.6;
    }
    .pipeline-step {
        border: 1px solid #E5EAF0;
        border-radius: 10px;
        padding: 15px 17px;
        margin-bottom: 10px;
        background: #FFFFFF;
    }
    .pipeline-index {
        color: #087D68;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 1px;
        margin-bottom: 4px;
    }
    .pipeline-heading {
        color: #0B2F59;
        font-size: 15px;
        font-weight: 750;
        margin-bottom: 4px;
    }
    .pipeline-copy {
        color: #64748B;
        font-size: 13px;
        line-height: 1.6;
    }
    .model-footer {
        border-top: 1px solid #E5EAF0;
        padding-top: 14px;
        margin-top: 30px;
        color: #8492A6;
        font-size: 12px;
    }
    div[data-testid="stTabs"] button[role="tab"] {
        font-weight: 650;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Re-apply shared theme styles after page-specific CSS so active theme wins.
apply_app_style()  # Re-apply theme after local page styles



# ============================================================
# 3. LOAD RECORDED EVALUATION DATA
# ============================================================

@st.cache_data

def load_model_metrics(path_string: str):
    """Read the project's recorded model evaluation results."""
    path = Path(path_string)
    if not path.exists():
        return None
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


try:
    metrics = load_model_metrics(str(METRICS_PATH))
    metrics_error = None
except (OSError, json.JSONDecodeError) as exc:
    metrics = None
    metrics_error = str(exc)


# ============================================================
# 4. DOCUMENTATION HEADER
# ============================================================

st.html(
    """
    <div class="page-header">
        <div class="page-eyebrow">
            TECHNICAL DOCUMENTATION · MODEL TRANSPARENCY
        </div>
        <h1 class="page-title">Model Information</h1>
        <p class="page-description">
            Understand the machine learning system powering Sauti Insights,
            from its architecture and prediction process to evaluation
            results, supported categories and known limitations.
        </p>
    </div>
    """
)

st.markdown(
    """
    <div class="model-signature">
        <div class="signature-label">Deployed classification approach</div>
        <div class="signature-value">
            Multilingual sentence embeddings + class-balanced Logistic Regression
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.caption(
    "This page documents the deployed classification approach and the "
    "recorded evaluation of its development model. It is separate from "
    "the customer-experience analytics presented elsewhere in the application."
)


# ============================================================
# 5. DOCUMENTATION SECTIONS
# ============================================================

spec_tab, pipeline_tab, evaluation_tab, taxonomy_tab, limitations_tab = st.tabs(
    [
        "Model specification",
        "Prediction pipeline",
        "Evaluation evidence",
        "Label taxonomy",
        "Limitations",
    ]
)


# ============================================================
# TAB 1: MODEL SPECIFICATION
# ============================================================

with spec_tab:
    st.markdown("### 1. Model specification")
    st.write(
        "The classifier analyses the text of a customer review and assigns "
        "it to one of the project's seven customer-experience categories. "
        "The deployed approach combines a multilingual sentence encoder "
        "with a supervised classification algorithm."
    )

    st.markdown("#### Architecture components")
    component_data = pd.DataFrame(
        [
            ("Text encoder", "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"),
            ("Representation", "Normalised sentence embeddings"),
            ("Classifier", "Scikit-learn Logistic Regression"),
            ("Class weighting", "balanced"),
            ("Maximum iterations", "3,000"),
            ("Random state", "42"),
            ("Prediction interface", "Class probabilities and highest-probability category"),
        ],
        columns=["Component", "Configured implementation"],
    )
    st.dataframe(component_data, use_container_width=True, hide_index=True)

    st.markdown("#### Why these components are used")
    st.markdown(
        "**Multilingual sentence encoder**  \n"
        "The encoder transforms the review text into a numerical representation "
        "that captures semantic information. The implementation normalises "
        "the resulting embeddings before classification."
    )
    st.markdown(
        "**Logistic Regression classifier**  \n"
        "The classifier learns the relationship between the sentence embeddings "
        "and the review categories. Class weighting is set to `balanced` to "
        "account for differences in category representation during training."
    )

    with st.expander("Development alternatives"):
        st.write(
            "TF-IDF-based alternatives were also explored during model "
            "development. The deployed approach documented on this page is "
            "the multilingual embedding model paired with balanced Logistic Regression."
        )


# ============================================================
# TAB 2: PREDICTION PIPELINE
# ============================================================

with pipeline_tab:
    st.markdown("### 2. Prediction pipeline")
    st.write(
        "The application uses the following sequence to turn an unstructured "
        "review into a structured category prediction."
    )

    pipeline_steps = [
        (
            "01 · INPUT",
            "Customer review text",
            "The review text is supplied to the classifier. The model's classification "
            "input is the text itself; the banking application name is not an input "
            "feature to this classifier.",
        ),
        (
            "02 · ENCODING",
            "Sentence embedding",
            "The multilingual MiniLM encoder converts the text into a numerical "
            "sentence embedding. Embeddings are normalised before classification.",
        ),
        (
            "03 · CLASSIFICATION",
            "Logistic Regression",
            "The trained classifier evaluates the embedding against the learned "
            "customer-experience categories.",
        ),
        (
            "04 · PROBABILITIES",
            "Class probability scores",
            "The classifier returns a probability score for each supported category.",
        ),
        (
            "05 · OUTPUT",
            "Predicted category and confidence",
            "The category with the highest probability is selected. That maximum "
            "probability is returned as the prediction confidence.",
        ),
    ]

    for index, (eyebrow, heading, description) in enumerate(pipeline_steps):
        st.markdown(
            f"""
            <div class="pipeline-step">
                <div class="pipeline-index">{eyebrow}</div>
                <div class="pipeline-heading">{heading}</div>
                <div class="pipeline-copy">{description}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if index < len(pipeline_steps) - 1:
            st.markdown(
                '<div style="color:#08B99C; padding-left:22px; '
                'font-size:17px; line-height:1;">↓</div>',
                unsafe_allow_html=True,
            )

    st.markdown("#### Interpreting confidence")
    st.info(
        "The confidence value is the model's probability output for its selected "
        "class. It is not a guarantee that the prediction is correct and should "
        "not be treated as a substitute for reviewing the original feedback."
    )

    st.markdown("#### Where classification is used")
    st.markdown(
        "- Single Review Classifier\n"
        "- CSV Upload classification workflow\n"
        "- Classification of eligible historical reviews without human labels"
    )


# ============================================================
# TAB 3: EVALUATION EVIDENCE
# ============================================================

with evaluation_tab:
    st.markdown("### 3. Evaluation evidence")
    st.write(
        "The following results are loaded from the project's recorded "
        "evaluation file. They describe the development model's performance "
        "on its frozen test set."
    )

    if metrics is None:
        st.warning(
            "The model metrics file could not be loaded. Confirm that "
            "`data/deployment/model_metrics.json` exists in the project directory."
        )
        if metrics_error:
            with st.expander("Technical error details"):
                st.code(metrics_error)
    else:
        summary = metrics.get("summary", {})
        test_size = metrics.get("test_size", 0)

        summary_rows = [
            ("Accuracy", summary.get("accuracy"), "Overall proportion of correct predictions"),
            ("Macro precision", summary.get("macro_precision"), "Precision averaged equally across categories"),
            ("Macro recall", summary.get("macro_recall"), "Recall averaged equally across categories"),
            ("Macro F1", summary.get("macro_f1"), "F1 averaged equally across categories"),
            ("Weighted F1", summary.get("weighted_f1"), "F1 weighted by category support"),
        ]
        summary_df = pd.DataFrame(
            [
                {
                    "Metric": name,
                    "Recorded result": f"{value:.2%}" if value is not None else "Not available",
                    "Interpretation": explanation,
                }
                for name, value, explanation in summary_rows
            ]
        )

        st.markdown("#### Overall evaluation")
        st.dataframe(summary_df, use_container_width=True, hide_index=True)
        st.caption(f"Evaluation sample: {test_size:,} reviews · Frozen test set")

        interval = metrics.get("macro_f1_95_interval", [])
        if len(interval) == 2:
            st.info(
                f"The recorded 95% bootstrap interval for Macro F1 is "
                f"**{interval[0]:.2%}–{interval[1]:.2%}**. This interval "
                "illustrates uncertainty around the evaluation estimate."
            )

        st.markdown("---")
        st.markdown("#### Results by category")
        per_class = metrics.get("per_class", {})
        if per_class:
            class_rows = []
            for category, values in per_class.items():
                class_rows.append(
                    {
                        "Category": category,
                        "Precision": values.get("precision", 0),
                        "Recall": values.get("recall", 0),
                        "F1-score": values.get("f1", 0),
                        "Test support": values.get("support", 0),
                    }
                )

            class_df = pd.DataFrame(class_rows)
            display_df = class_df.copy()
            for column in ["Precision", "Recall", "F1-score"]:
                display_df[column] = display_df[column].map(lambda value: f"{value:.1%}")
            st.dataframe(display_df, use_container_width=True, hide_index=True)

            st.markdown("#### F1-score comparison")
            chart_df = class_df.set_index("Category")[["F1-score"]].sort_values("F1-score")
            st.bar_chart(chart_df, color="#08B99C")
            st.caption(
                "The number of test examples differs substantially between categories. "
                "Interpret scores alongside the Test support column."
            )

        st.markdown("---")
        st.markdown("#### Confusion matrix")
        confusion = metrics.get("confusion_matrix", {})
        labels = confusion.get("labels", [])
        counts = confusion.get("counts", [])
        if labels and counts:
            confusion_df = pd.DataFrame(counts, index=labels, columns=labels)
            confusion_df.index.name = "Actual ↓"
            confusion_df.columns.name = "Predicted →"
            st.caption(
                "Rows represent actual categories and columns represent predicted "
                "categories. Values on the diagonal are correct classifications; "
                "off-diagonal values show where categories were confused."
            )
            st.dataframe(
                confusion_df.style.background_gradient(cmap="YlGn", axis=None),
                use_container_width=True,
            )

        st.markdown("---")
        st.markdown("#### How to interpret these results")
        st.markdown(
            "- **Accuracy and weighted F1** are influenced by the category distribution.\n"
            "- **Macro F1** gives each category equal weight and helps reveal weaker "
            "performance on less represented categories.\n"
            "- Category-level results with very small test support are less stable "
            "and should be interpreted cautiously."
        )

        notes = metrics.get("notes", [])
        if notes:
            with st.expander("Evaluation and training context", expanded=True):
                for note in notes:
                    st.markdown(f"- {note}")

        st.caption("Source: `data/deployment/model_metrics.json`")


# ============================================================
# TAB 4: LABEL TAXONOMY
# ============================================================

with taxonomy_tab:
    st.markdown("### 4. Label taxonomy")
    st.write(
        "The classifier predicts one of the following seven labels. "
        "These definitions describe the intended scope of each category."
    )

    category_descriptions = [
        (
            "APP_PERFORMANCE",
            "App speed, crashes, loading delays, freezing and other technical performance problems.",
        ),
        (
            "CUSTOMER_SUPPORT",
            "Experiences involving customer service, assistance, communication and issue resolution.",
        ),
        (
            "LOGIN_AUTHENTICATION",
            "Login failures, password problems, OTP difficulties and account authentication.",
        ),
        (
            "OTHER / UNCLEAR",
            "Feedback that is too broad, ambiguous or outside the scope of the other categories.",
        ),
        (
            "POSITIVE_EXPERIENCE",
            "Positive feedback expressing satisfaction, convenience, appreciation or a good experience.",
        ),
        (
            "SERVICE_LIMITATIONS",
            "Unavailable features, restricted functionality or limitations in the services offered.",
        ),
        (
            "TRANSACTION_ISSUES",
            "Failed, delayed, reversed or otherwise problematic financial transactions.",
        ),
    ]

    taxonomy_df = pd.DataFrame(
        category_descriptions,
        columns=["Model label", "Intended category meaning"],
    )
    st.dataframe(taxonomy_df, use_container_width=True, hide_index=True)
    st.caption(
        "A review may contain more than one idea, but this classifier returns "
        "one highest-probability category for each prediction."
    )


# ============================================================
# TAB 5: LIMITATIONS AND RESPONSIBLE USE
# ============================================================

with limitations_tab:
    st.markdown("### 5. Limitations and responsible use")
    st.write(
        "The classifier helps organise customer feedback at scale. Its outputs "
        "must be considered in the context of the training data, evaluation "
        "sample and ambiguity of natural language."
    )

    limitation_sections = [
        (
            "Uneven category representation",
            "The evaluation set contains very different numbers of examples per "
            "category. POSITIVE_EXPERIENCE has substantially more test examples "
            "than CUSTOMER_SUPPORT or TRANSACTION_ISSUES. Estimates for categories "
            "with few examples are therefore less stable.",
        ),
        (
            "Differences in category performance",
            "The recorded results show stronger performance for some categories "
            "than others. Predictions involving CUSTOMER_SUPPORT, "
            "SERVICE_LIMITATIONS and TRANSACTION_ISSUES require particular care.",
        ),
        (
            "Ambiguous customer language",
            "Short reviews, mixed feedback, slang, spelling variations, sarcasm "
            "and reviews describing several issues may be difficult to assign "
            "to a single category.",
        ),
        (
            "Evaluation does not equal final-model validation",
            "The recorded evaluation metrics describe the development model on "
            "the frozen test set. The saved final model was retrained using all "
            "1,500 labelled reviews and does not have a separate held-out score "
            "in the supplied evaluation record.",
        ),
        (
            "Confidence is not correctness",
            "The confidence score is the highest probability returned by the "
            "classifier. A high score does not prove that the predicted category "
            "is correct.",
        ),
    ]

    for heading, description in limitation_sections:
        with st.expander(heading, expanded=False):
            st.write(description)

    st.warning(
        "Treat predictions as model-generated guidance. For important "
        "operational decisions, review the original customer feedback and "
        "apply human judgement."
    )

    st.markdown("#### Recommended interpretation practices")
    st.markdown(
        "- Read category summaries as signals for further investigation, not as "
        "a replacement for examining individual reviews.\n"
        "- Consider test support when comparing category-level metrics.\n"
        "- Distinguish human-annotated labels from model-generated predictions.\n"
        "- Reassess performance as more representative labelled reviews become available."
    )


# ============================================================
# 6. FOOTER
# ============================================================

st.markdown(
    """
    <div class="model-footer">
        Sauti Insights · Kenyan Digital Banking Customer Voice Intelligence
        <br>Model documentation and evaluation reference
    </div>
    """,
    unsafe_allow_html=True,
)

