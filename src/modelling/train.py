"""Run baseline classification experiments."""

from src.modelling.baseline import build_majority_baseline
from src.modelling.model_pipeline import build_models
from src.modelling.splits import split_dataset
from src.evaluation.metrics import evaluate_model


def run_experiment(data, experiment_name):
    """Train and evaluate all baseline models on one dataset."""

    print(f"\n{'=' * 60}")
    print(f"EXPERIMENT: {experiment_name}")
    print(f"{'=' * 60}")

    train_data, test_data = split_dataset(data)

    X_train = train_data["content"]
    y_train = train_data["primary_category"]

    X_test = test_data["content"]
    y_test = test_data["primary_category"]

    labels = sorted(data["primary_category"].unique())

    print(f"Training reviews: {len(train_data)}")
    print(f"Testing reviews: {len(test_data)}")
    print(f"Categories: {len(labels)}")

    models = {
        "Majority-class baseline": build_majority_baseline(),
        **build_models(),
    }

    results = {}

    for model_name, model in models.items():
        print(f"\nTraining: {model_name}")

        model.fit(X_train, y_train)

        summary, per_class, confusion = evaluate_model(
            model,
            X_test,
            y_test,
            labels,
        )

        results[model_name] = {
            "model": model,
            "summary": summary,
            "per_class": per_class,
            "confusion_matrix": confusion,
        }

        print("\nPerformance:")
        for metric, value in summary.items():
            print(f"{metric}: {value:.4f}")

    return results