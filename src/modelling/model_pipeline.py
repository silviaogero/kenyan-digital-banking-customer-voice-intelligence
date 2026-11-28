"""Build comparable TF-IDF classification models."""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.svm import LinearSVC


def build_word_vectorizer():
    """Build the shared word-level TF-IDF representation."""
    return TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2),
        min_df=2,
        max_df=0.95,
        sublinear_tf=True,
    )


def build_models():
    """Return four core models for the baseline comparison."""

    models = {
        "B1 Word TF-IDF + Logistic Regression": Pipeline([
            ("tfidf", build_word_vectorizer()),
            ("classifier", LogisticRegression(
                max_iter=2000,
                random_state=42,
            )),
        ]),

        "M1 Word TF-IDF + Multinomial Naive Bayes": Pipeline([
            ("tfidf", build_word_vectorizer()),
            ("classifier", MultinomialNB()),
        ]),

        "M2 Word TF-IDF + Linear SVM": Pipeline([
            ("tfidf", build_word_vectorizer()),
            ("classifier", LinearSVC(
                random_state=42,
            )),
        ]),

        "M3 Word + Character TF-IDF + Logistic Regression": Pipeline([
            ("features", FeatureUnion([
                ("word", build_word_vectorizer()),
                ("character", TfidfVectorizer(
                    analyzer="char_wb",
                    ngram_range=(2, 5),
                    min_df=2,
                    max_features=50000,
                    sublinear_tf=True,
                )),
            ])),
            ("classifier", LogisticRegression(
                max_iter=2000,
                random_state=42,
            )),
        ]),
    }

    return models