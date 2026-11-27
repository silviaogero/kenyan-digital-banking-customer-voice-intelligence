"""Run shared cross-validation experiments for banking review classification."""

import pandas as pd
from sklearn.base import clone
from sklearn.metrics import f1_score

from src.modelling.baseline import build_majority_baseline
from src.modelling.model_pipeline import build_models
from src.modelling.splits import make_cv_splits


def run_cross_validation(data, n_splits=5):
    """Evaluate all core models using identical group-aware CV folds."""

    labels = sorted(data["primary_category"].unique())
    folds = make_cv_splits(data, n_splits=n_splits)

    models = {
        "B0 Majority-class baseline": build_majority_baseline(),
        **build_models(),
    }

    fold_results = []
    prediction_results = []

    print(f"Reviews: {len(data)}")
    print(f"Categories: {len(labels)}")
    print(f"Models: {len(models)}")
    print(f"Cross-validation folds: {len(folds)}")

    for model_name, model in models.items():
        print(f"\nEvaluating: {model_name}")

        for fold_number, (train_indices, validation_indices) in enumerate(
            folds, start=1
        ):
            X_train = data.iloc[train_indices]["content"]
            y_train = data.iloc[train_indices]["primary_category"]

            X_validation = data.iloc[validation_indices]["content"]
            y_validation = data.iloc[validation_indices]["primary_category"]

            fitted_model = clone(model)
            fitted_model.fit(X_train, y_train)

            predictions = fitted_model.predict(X_validation)

            macro_f1 = f1_score(
                y_validation,
                predictions,
                labels=labels,
                average="macro",
                zero_division=0,
            )

            fold_results.append({
                "model": model_name,
                "fold": fold_number,
                "training_size": len(train_indices),
                "validation_size": len(validation_indices),
                "macro_f1": macro_f1,
            })

            prediction_results.extend(
                {
                    "model": model_name,
                    "fold": fold_number,
                    "actual": actual,
                    "predicted": predicted,
                }
                for actual, predicted in zip(y_validation, predictions)
            )

            print(f"  Fold {fold_number}: Macro-F1 = {macro_f1:.4f}")

    fold_results = pd.DataFrame(fold_results)
    prediction_results = pd.DataFrame(prediction_results)

    summary = (
        fold_results.groupby("model")["macro_f1"]
        .agg(["mean", "std", "min", "max"])
        .sort_values("mean", ascending=False)
    )

    summary.columns = [
        "mean_macro_f1",
        "std_macro_f1",
        "min_macro_f1",
        "max_macro_f1",
    ]

    return fold_results, prediction_results, summary