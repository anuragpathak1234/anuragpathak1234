"""Evaluate the model on original and shifted test images."""
import json
from pathlib import Path

import numpy as np
from sklearn.metrics import confusion_matrix, f1_score

from digitlens import K, SEED, classify, load_split, shift

ROOT = Path(__file__).parent


def measure(truth, predicted):
    return {
        "correct": int(np.sum(truth == predicted)),
        "accuracy": round(float(np.mean(truth == predicted)), 6),
        "macro_f1": round(float(f1_score(truth, predicted, average="macro")), 6),
        "confusion": confusion_matrix(truth, predicted, labels=range(10)).tolist(),
    }


def experiment():
    pictures, labels, train, test = load_split()
    truth = labels[test]
    majority = int(np.bincount(labels[train]).argmax())
    report = {
        "seed": SEED, "k": K, "train": len(train), "test": len(test),
        "majority_digit": majority,
        "baseline": measure(truth, np.full_like(truth, majority)),
        "runs": {},
    }
    for dx in (0, -1, 1):
        queries = shift(pictures[test], dx)
        for align in (False, True):
            mode = "aligned" if align else "plain"
            key = f"{mode}_{dx}"
            pred, _, _ = classify(
                queries, pictures[train], labels[train], align=align
            )
            result = measure(truth, pred)
            result["mistakes"] = [
                {"test_index": int(i), "actual": int(truth[i]), "guess": int(pred[i])}
                for i in np.flatnonzero(truth != pred)
            ]
            report["runs"][key] = result
    return report


if __name__ == "__main__":
    results = experiment()
    for name, run in results["runs"].items():
        print(f"{name:12}  {run['correct']}/{results['test']}  "
              f"accuracy {run['accuracy']:.2%}  macro F1 {run['macro_f1']:.4f}")
    (ROOT / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
