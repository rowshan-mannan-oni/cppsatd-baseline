from sklearn.metrics import matthews_corrcoef
from statsmodels.stats.contingency_tables import mcnemar as sm_mcnemar

import pytest

from src import metrics

# Hand-worked toy set:
#   idx  true            pred
#   0    Design/Code     Design/Code   (correct)
#   1    Design/Code     Requirement   (wrong)
#   2    Requirement     Requirement   (correct)
#   3    Requirement     Requirement   (correct)
#   4    Documentation   Design/Code   (wrong)
TOY_Y_TRUE = ["Design/Code", "Design/Code", "Requirement", "Requirement", "Documentation"]
TOY_Y_PRED = ["Design/Code", "Requirement", "Requirement", "Requirement", "Design/Code"]


def test_classification_report_full_set():
    report = metrics.classification_report(TOY_Y_TRUE, TOY_Y_PRED)

    assert report["labels"] == ["Design/Code", "Documentation", "Requirement"]
    assert report["per_class_f1"] == pytest.approx(
        {"Design/Code": 0.5, "Documentation": 0.0, "Requirement": 0.8}
    )
    assert report["macro_f1"] == pytest.approx(1.3 / 3)
    assert report["macro_f1_no_doc"] == pytest.approx(0.65)
    assert report["accuracy"] == pytest.approx(0.6)
    assert report["confusion_matrix"] == [[1, 0, 1], [1, 0, 0], [0, 0, 2]]
    assert report["mcc"] == pytest.approx(matthews_corrcoef(TOY_Y_TRUE, TOY_Y_PRED))


def test_classification_report_exclude_documentation_filters_samples():
    report = metrics.classification_report(TOY_Y_TRUE, TOY_Y_PRED, exclude_documentation=True)

    assert report["labels"] == ["Design/Code", "Requirement"]
    assert report["macro_f1"] == pytest.approx(11 / 15)  # (2/3 + 4/5) / 2
    assert report["accuracy"] == pytest.approx(0.75)
    assert report["confusion_matrix"] == [[1, 1], [0, 2]]

    # (a) macro_f1_no_doc on the unfiltered set vs (b) macro_f1 with Documentation rows
    # dropped entirely are different questions and must not collapse to the same number:
    # (b) also removes Documentation's false-positive hit against Design/Code's precision.
    full_report = metrics.classification_report(TOY_Y_TRUE, TOY_Y_PRED)
    assert report["macro_f1"] != pytest.approx(full_report["macro_f1_no_doc"])


def test_classification_report_no_documentation_present_is_a_noop():
    y_true = ["Requirement", "Requirement", "Defect"]
    y_pred = ["Requirement", "Defect", "Defect"]
    report = metrics.classification_report(y_true, y_pred)
    assert report["macro_f1"] == pytest.approx(report["macro_f1_no_doc"])


def test_mcnemar_matches_hand_derived_contingency_table():
    y_true = [1, 0, 1, 0, 1, 0, 1, 0, 1, 0]
    pred_a = [1, 0, 1, 0, 1, 0, 1, 0, 0, 0]  # wrong only at index 8
    pred_b = [0, 1, 0, 0, 1, 0, 1, 0, 1, 0]  # wrong at indices 0, 1, 2

    result = metrics.mcnemar(pred_a, pred_b, y_true)

    # hand count: both correct=6, a-correct/b-wrong=3, a-wrong/b-correct=1, both wrong=0
    expected = sm_mcnemar([[6, 3], [1, 0]], exact=True)
    assert result["statistic"] == pytest.approx(expected.statistic)
    assert result["pvalue"] == pytest.approx(expected.pvalue)
    assert result["pvalue"] == pytest.approx(0.625, abs=1e-3)


def test_bootstrap_macro_f1_ci_is_deterministic_and_contains_point_estimate():
    y_true = ["Design/Code", "Design/Code", "Requirement", "Requirement", "Design/Code", "Requirement"] * 5
    y_pred = ["Design/Code", "Requirement", "Requirement", "Requirement", "Design/Code", "Design/Code"] * 5

    result_a = metrics.bootstrap_macro_f1_ci(y_true, y_pred, resamples=200, seed=13)
    result_b = metrics.bootstrap_macro_f1_ci(y_true, y_pred, resamples=200, seed=13)

    assert result_a == result_b  # same seed -> identical resample draws
    assert result_a["ci_low"] <= result_a["macro_f1"] <= result_a["ci_high"]
    assert result_a["ci_low"] < result_a["ci_high"]  # data has variance; CI must not collapse

    result_other_seed = metrics.bootstrap_macro_f1_ci(y_true, y_pred, resamples=200, seed=42)
    assert result_other_seed["macro_f1"] == pytest.approx(result_a["macro_f1"])  # point estimate is seed-independent
