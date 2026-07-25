"""Metrics and significance testing.

Owner: Hamim. Week 0.

Reported everywhere:
  - macro-F1 (headline), per-class P/R/F1, MCC, confusion matrix
  - accuracy ONLY where prior work forces the comparison, and never alone
  - macro-F1 both WITH and WITHOUT the 46-example Documentation class, so a
    7-instance-per-fold category cannot dominate the narrative in either direction

Significance:
  - McNemar's test on paired predictions for model-vs-model on T1/T1b
  - bootstrap 95% CIs, 10,000 resamples, on macro-F1 for T2

Predictions must be persisted per run, not just the scalars -- McNemar needs the pairs.
"""

BOOTSTRAP_RESAMPLES = 10_000


def classification_report(y_true, y_pred, *, exclude_documentation=False):
    raise NotImplementedError


def mcnemar(pred_a, pred_b, y_true):
    raise NotImplementedError


def bootstrap_macro_f1_ci(y_true, y_pred, resamples=BOOTSTRAP_RESAMPLES):
    raise NotImplementedError
