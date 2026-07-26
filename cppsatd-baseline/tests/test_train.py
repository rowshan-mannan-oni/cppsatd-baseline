"""train.py tests. Synthetic rows only -- no CppSATD data, no GPU.

The end-to-end test uses the real microsoft/codebert-base tokenizer with a small
randomly-initialised model of the same architecture: real tokenisation and a real
Trainer loop, without waiting on 125M parameters to converge on fake data.
"""

import json

import pytest
import yaml

from src import registry, train

CODEBERT = "microsoft/codebert-base"


def _rows(n, *, label_cycle=(0, 1)):
    return [
        {
            "projectname": "tensorflow",
            "comment_id": str(i),
            "commenttext": "// TODO: fix this later" if i % 2 else "// increments counter",
            "preceding_code": "int f() {",
            "succeeding_code": "return 1; }",
            "label": label_cycle[i % len(label_cycle)],
        }
        for i in range(n)
    ]


def _config(tmp_path, **overrides):
    config = {
        "run_id": "test_run",
        "task": "t1b",
        "split": "t1b_strat",
        "model": "_TINY",
        "model_name": CODEBERT,
        "context": "C0",
        "imbalance": "I0",
        "seed": 13,
        "train": {
            "max_length": 32,
            "batch_size": 4,
            "grad_accum": 1,
            "lr": 5.0e-5,
            "epochs": 1,
            "warmup_ratio": 0.1,
            "weight_decay": 0.01,
            "early_stopping_patience": 2,
            "fp16": True,  # must be ignored on a non-CUDA box, not crash
        },
    }
    config.update(overrides)
    return config


def test_config_hash_is_stable_and_order_independent():
    a = {"model": "M2", "seed": 13}
    b = {"seed": 13, "model": "M2"}
    assert train.config_hash(a) == train.config_hash(b)
    assert train.config_hash(a) != train.config_hash({"model": "M3", "seed": 13})


def test_task_labels():
    assert train.task_labels("t1") == ["NON-SATD", "SATD"]
    assert train.task_labels("t1b") == ["NON-SATD", "SATD"]
    assert train.task_labels("t2") == list(train.data.SATD_CLASSES)
    assert len(train.task_labels("t2")) == 5


def test_build_model_rejects_seq2seq_models_with_a_useful_message():
    """M3/M4 have no adapter yet -- that must fail loudly, not silently mis-train."""
    for model_id in ("M3", "M4"):
        with pytest.raises(NotImplementedError, match="seq2seq"):
            train.build_model({"model": model_id, "model_name": CODEBERT}, num_labels=2)


def test_run_from_config_requires_splits_until_rowshans_json_lands():
    with pytest.raises(NotImplementedError, match="frozen splits"):
        train.run_from_config(_config(None))


def test_compute_metrics_fn_maps_indices_to_label_names():
    import numpy as np

    fn = train.compute_metrics_fn(["NON-SATD", "SATD"])
    logits = np.array([[2.0, 0.1], [0.1, 2.0], [2.0, 0.1], [0.1, 2.0]])
    labels = np.array([0, 1, 0, 1])
    out = fn((logits, labels))
    assert out["accuracy"] == pytest.approx(1.0)
    assert out["macro_f1"] == pytest.approx(1.0)


def test_encode_uses_c0_without_context_module():
    from transformers import AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(CODEBERT)
    rows = _rows(4)
    ds = train.encode(rows, [r["label"] for r in rows], tokenizer, "C0", 32)
    assert len(ds) == 4
    item = ds[0]
    assert item["input_ids"].shape[0] == 32
    assert "labels" in item


def test_encode_raises_for_unimplemented_context_conditions():
    from transformers import AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(CODEBERT)
    rows = _rows(2)
    with pytest.raises(NotImplementedError, match="src/context.py"):
        train.encode(rows, [r["label"] for r in rows], tokenizer, "C2", 32)


@pytest.mark.slow
def test_end_to_end_run_produces_registry_record_and_predictions(tmp_path, monkeypatch):
    """G0 shape: a config in -> a valid registry row + paired predictions on disk."""
    monkeypatch.setattr(train, "LOGS_DIR", tmp_path / "logs")

    config = _config(tmp_path)
    splits = {"train": _rows(16), "val": _rows(8), "test": _rows(8)}

    record = train.run_from_config(config, splits=splits)

    # the record must satisfy the registry contract exactly
    required = set(registry.COLUMNS) - set(registry.AUTO_FILLED_COLUMNS)
    assert set(record) == required

    assert record["run_id"] == "test_run"
    assert 0.0 <= record["macro_f1"] <= 1.0
    assert record["wall_clock_s"] > 0
    assert json.loads(record["per_class_f1_json"])  # valid JSON, non-empty

    # predictions must be paired and per-example, or W6's McNemar is impossible
    predictions_path = tmp_path / "logs" / "test_run" / "predictions.jsonl"
    lines = predictions_path.read_text().strip().splitlines()
    assert len(lines) == len(splits["test"])
    first = json.loads(lines[0])
    assert set(first) == {"projectname", "comment_id", "y_true", "y_pred"}
    assert first["y_true"] in ("NON-SATD", "SATD")


@pytest.mark.slow
def test_end_to_end_record_is_acceptable_to_the_registry(tmp_path, monkeypatch):
    """Closes the loop: train.py's output actually appends, no schema drift."""
    monkeypatch.setattr(train, "LOGS_DIR", tmp_path / "logs")
    monkeypatch.setattr(registry, "is_dirty", lambda paths=registry.DIRTY_CHECK_PATHS: False)
    monkeypatch.setattr(registry, "current_git_sha", lambda: "testsha")

    record = train.run_from_config(
        _config(tmp_path),
        splits={"train": _rows(16), "val": _rows(8), "test": _rows(8)},
    )

    results_path = tmp_path / "results.csv"
    registry.append(record, results_path=results_path)

    lines = results_path.read_text().strip().splitlines()
    assert len(lines) == 2  # header + the row
    assert lines[0].split(",") == list(registry.COLUMNS)


def test_example_config_parses_and_carries_the_fixed_defaults():
    """Item 7: the hyperparameter defaults are a committed artifact, not folklore."""
    path = train.REPO_ROOT / "configs" / "EXAMPLE_m2_t1b_c0_s42.yaml"
    config = yaml.safe_load(path.read_text())

    assert config["train"]["lr"] == 2.0e-5
    assert config["train"]["batch_size"] == 16
    assert config["train"]["epochs"] == 5
    assert config["train"]["warmup_ratio"] == 0.1
    assert config["train"]["max_length"] == 512
    assert config["train"]["early_stopping_patience"] == 2
    assert config["seed"] in (13, 42, 1337)
    assert config["context"] in train.data.CONTEXT_CONDITIONS
