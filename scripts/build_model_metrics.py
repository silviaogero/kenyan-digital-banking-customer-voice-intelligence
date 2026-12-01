"""Write data/deployment/model_metrics.json for the Model information page.

Usage, from the project root::

    python -m scripts.build_model_metrics

Trains the final model type (multilingual embeddings + balanced logistic regression) on the
development reviews, scores it once on the frozen 308-review test set, and saves the metrics.
It changes no data and no saved model. Encoding about 1,500 reviews takes a minute or two.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from src.deployment.metrics import build_metrics

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPECTED_MACRO_F1 = 0.587  # reported in notebook 10


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", default=str(PROJECT_ROOT / "data" / "deployment" / "model_metrics.json"))
    args = parser.parse_args()

    from src.modelling.data import load_modelling_dataset
    from src.modelling.embedding_model import build_embedding_classifier, encode_reviews

    development, test = load_modelling_dataset()
    development = development.reset_index(drop=True)
    test = test.reset_index(drop=True)
    labels = sorted(set(development["primary_category"]) | set(test["primary_category"]))

    model = build_embedding_classifier().fit(
        encode_reviews(development["content"]), development["primary_category"]
    )
    predictions = model.predict(encode_reviews(test["content"]))

    metrics = build_metrics(
        test["primary_category"], predictions, labels,
        model_name="E1 Multilingual embeddings + Logistic Regression (balanced)",
    )
    macro_f1 = metrics["summary"]["macro_f1"]
    low, high = metrics["macro_f1_95_interval"]
    print(f"Test reviews: {metrics['test_size']}")
    print(f"Macro-F1 {macro_f1:.3f} (95% interval {low:.3f} to {high:.3f}), "
          f"accuracy {metrics['summary']['accuracy']:.3f}")
    if abs(macro_f1 - EXPECTED_MACRO_F1) > 0.005:
        print(f"The macro-F1 differs from the {EXPECTED_MACRO_F1} reported in notebook 10, "
              "so nothing was written. Check the data and package versions.")
        return 1

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
