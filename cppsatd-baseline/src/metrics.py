"""Metrics and significance testing.

Owner: Hamim. Week 0.

Reported everywhere:
  - macro-F1 (headline), per-class P/R/F1, MCC, confusion matrix
  - accuracy ONLY where prior work forces the comparison, and never alone
  - macro-F1 both WITH and WITHOUT the 46-example Documentation class, so a
    7-instance-per-fold category cannot dominate the narrative in either direction

`classification_report`'s `exclude_documentation` flag and its always-present
`macro_f1_no_doc` field answer two different questions and must not be conflated:
  - `macro_f1_no_doc` drops only Documentation's own F1 from the average; Documentation
    samples are still scored, so their misclassifications still count against the
    precision of whichever class they were predicted as.
  - `exclude_documentation=True` removes every Documentation-true row before computing
    anything, so accuracy and the other classes' precision also change.

Significance:
  - McNemar's test on paired predictions for model-vs-model on T1/T1b
  - bootstrap 95% CIs, 10,000 resamples, on macro-F1 for T2

Predictions must be persisted per run, not just the scalars -- McNemar needs the pairs.
"""

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    matthews_corrcoef,
    precision_score,
    recall_score,
)
from statsmodels.stats.contingency_tables import mcnemar as _sm_mcnemar

BOOTSTRAP_RESAMPLES = 10_000
DOCUMENTATION_LABEL = "Documentation"


def _sorted_labels(y_true, y_pred):
    return sorted(set(y_true) | set(y_pred))


def classification_report(y_true, y_pred, *, exclude_documentation=False):
    y_true = list(y_true)
    y_pred = list(y_pred)

    if exclude_documentation:
        keep = [t != DOCUMENTATION_LABEL for t in y_true]
        y_true = [t for t, k in zip(y_true, keep) if k]
        y_pred = [p for p, k in zip(y_pred, keep) if k]

    labels = _sorted_labels(y_true, y_pred)

    f1 = f1_score(y_true, y_pred, labels=labels, average=None, zero_division=0)
    precision = precision_score(y_true, y_pred, labels=labels, average=None, zero_division=0)
    recall = recall_score(y_true, y_pred, labels=labels, average=None, zero_division=0)

    per_class_f1 = dict(zip(labels, (float(x) for x in f1)))
    per_class_precision = dict(zip(labels, (float(x) for x in precision)))
    per_class_recall = dict(zip(labels, (float(x) for x in recall)))

    macro_f1 = float(np.mean(f1)) if len(f1) else float("nan")

    no_doc_scores = [score for label, score in per_class_f1.items() if label != DOCUMENTATION_LABEL]
    macro_f1_no_doc = float(np.mean(no_doc_scores)) if no_doc_scores else float("nan")

    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "macro_f1": macro_f1,
        "macro_f1_no_doc": macro_f1_no_doc,
        "per_class_f1": per_class_f1,
        "per_class_precision": per_class_precision,
        "per_class_recall": per_class_recall,
        "mcc": float(matthews_corrcoef(y_true, y_pred)),
        "confusion_matrix": confusion_matrix(y_true, y_pred, labels=labels).tolist(),
        "labels": labels,
    }


def mcnemar(pred_a, pred_b, y_true):
    """McNemar's exact test on paired per-example correctness of two models.

    Returns {"statistic": float, "pvalue": float}.
    """
    correct_a = np.asarray(pred_a) == np.asarray(y_true)
    correct_b = np.asarray(pred_b) == np.asarray(y_true)

    both_correct = int(np.sum(correct_a & correct_b))
    a_only = int(np.sum(correct_a & ~correct_b))
    b_only = int(np.sum(~correct_a & correct_b))
    both_wrong = int(np.sum(~correct_a & ~correct_b))

    table = [[both_correct, a_only], [b_only, both_wrong]]
    result = _sm_mcnemar(table, exact=True)
    return {"statistic": float(result.statistic), "pvalue": float(result.pvalue)}


def bootstrap_macro_f1_ci(y_true, y_pred, resamples=BOOTSTRAP_RESAMPLES, *, seed=None, confidence=0.95):
    """Bootstrap CI on macro-F1 by resampling paired (y_true, y_pred) rows with replacement.

    Returns {"macro_f1": point estimate, "ci_low": .., "ci_high": .., "resamples": int}.
    Deterministic for a given `seed`.
    """
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    n = len(y_true)
    rng = np.random.default_rng(seed)

    point_estimate = f1_score(y_true, y_pred, average="macro", zero_division=0)

    scores = np.empty(resamples)
    for i in range(resamples):
        idx = rng.integers(0, n, size=n)
        scores[i] = f1_score(y_true[idx], y_pred[idx], average="macro", zero_division=0)

    alpha = (1 - confidence) / 2
    ci_low, ci_high = np.quantile(scores, [alpha, 1 - alpha])

    return {
        "macro_f1": float(point_estimate),
        "ci_low": float(ci_low),
        "ci_high": float(ci_high),
        "resamples": resamples,
    }
