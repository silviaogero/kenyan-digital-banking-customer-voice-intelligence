"""Run the multilingual sentence-embedding experiment."""

from src.modelling.data import load_reconciled_dataset
from src.modelling.splits import split_dataset
from src.modelling.embedding_train import run_embedding_cross_validation


def main():
    data = load_reconciled_dataset()

    development_data, test_data = split_dataset(data)

    print("\nDevelopment data:", len(development_data))
    print("Test data reserved and untouched:", len(test_data))

    fold_results, prediction_results, summary = (
        run_embedding_cross_validation(development_data)
    )

    print("\nFold results:")
    print(fold_results.to_string(index=False))

    print("\nExperiment summary:")
    print(summary.to_string())

    fold_results.to_csv(
        "embedding_fold_results.csv", index=False
    )
    prediction_results.to_csv(
        "embedding_oof_predictions.csv", index=False
    )
    summary.to_csv(
        "embedding_experiment_summary.csv"
    )

    print("\nResults saved successfully.")


if __name__ == "__main__":
    main()