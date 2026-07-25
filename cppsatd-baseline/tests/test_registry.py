import csv
import subprocess

import pytest

from src import registry

SAMPLE_RECORD = {
    "run_id": "toy_m2_t1b_c0_s42",
    "task": "t1b",
    "model": "M2",
    "context": "C0",
    "imbalance": "I0",
    "split": "t1b_strat",
    "seed": 42,
    "macro_f1": 0.81,
    "macro_f1_no_doc": 0.85,
    "per_class_f1_json": "{}",
    "per_class_p_json": "{}",
    "per_class_r_json": "{}",
    "mcc": 0.6,
    "accuracy": 0.83,
    "config_hash": "deadbeef",
    "wall_clock_s": 12.3,
    "predictions_path": "runs/logs/toy_m2_t1b_c0_s42/predictions.csv",
}


def _stub_git(monkeypatch, *, dirty=False, sha="fixedsha123"):
    monkeypatch.setattr(registry, "is_dirty", lambda paths=registry.DIRTY_CHECK_PATHS: dirty)
    monkeypatch.setattr(registry, "current_git_sha", lambda: sha)


def test_append_writes_header_then_row(tmp_path, monkeypatch):
    _stub_git(monkeypatch)
    results_path = tmp_path / "results.csv"

    registry.append(SAMPLE_RECORD, results_path=results_path)

    with open(results_path, newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 1
    assert rows[0]["run_id"] == "toy_m2_t1b_c0_s42"
    assert rows[0]["git_sha"] == "fixedsha123"
    assert rows[0]["timestamp"]  # auto-filled, non-empty
    assert set(rows[0]) == set(registry.COLUMNS)


def test_append_second_row_does_not_repeat_header(tmp_path, monkeypatch):
    _stub_git(monkeypatch)
    results_path = tmp_path / "results.csv"

    registry.append(SAMPLE_RECORD, results_path=results_path)
    registry.append({**SAMPLE_RECORD, "run_id": "toy_run_2", "seed": 13}, results_path=results_path)

    lines = results_path.read_text().splitlines()
    assert lines[0].startswith("run_id,")
    assert len(lines) == 3  # header + 2 rows


def test_append_rejects_missing_column(tmp_path, monkeypatch):
    _stub_git(monkeypatch)
    incomplete = {k: v for k, v in SAMPLE_RECORD.items() if k != "macro_f1"}

    with pytest.raises(ValueError, match="macro_f1"):
        registry.append(incomplete, results_path=tmp_path / "results.csv")


def test_append_rejects_unknown_column(tmp_path, monkeypatch):
    _stub_git(monkeypatch)
    bogus = {**SAMPLE_RECORD, "extra_field": "nope"}

    with pytest.raises(ValueError, match="extra_field"):
        registry.append(bogus, results_path=tmp_path / "results.csv")


def test_append_refuses_when_dirty(tmp_path, monkeypatch):
    _stub_git(monkeypatch, dirty=True)

    with pytest.raises(RuntimeError, match="dirty"):
        registry.append(SAMPLE_RECORD, results_path=tmp_path / "results.csv")


def test_append_allow_dirty_override(tmp_path, monkeypatch):
    _stub_git(monkeypatch, dirty=True)
    results_path = tmp_path / "results.csv"

    registry.append(SAMPLE_RECORD, results_path=results_path, allow_dirty=True)

    assert results_path.exists()


def test_is_dirty_scopes_git_status_to_expected_paths(monkeypatch):
    captured = {}

    def fake_check_output(cmd, cwd, text):
        captured["cmd"] = cmd
        return ""

    monkeypatch.setattr(subprocess, "check_output", fake_check_output)

    registry.is_dirty()

    assert captured["cmd"][-3:] == list(registry.DIRTY_CHECK_PATHS)
