import time
from pathlib import Path

import yaml

from scripts import runner


def _write_config(queue_dir, name, payload):
    path = Path(queue_dir) / name
    path.write_text(yaml.safe_dump(payload))
    return path


def _fake_executor_ok(config):
    return {
        "run_id": config["run_id"],
        "task": "t1b",
        "model": "M2",
        "context": "C0",
        "imbalance": "I0",
        "split": "t1b_strat",
        "seed": 42,
        "macro_f1": 0.8,
        "macro_f1_no_doc": 0.8,
        "per_class_f1_json": "{}",
        "per_class_p_json": "{}",
        "per_class_r_json": "{}",
        "mcc": 0.5,
        "accuracy": 0.8,
        "config_hash": "abc",
        "wall_clock_s": 1.0,
        "predictions_path": "runs/logs/x/predictions.csv",
    }


def test_priority_prefix_beats_arrival_order(tmp_path, monkeypatch):
    queue_dir = tmp_path / "queue"
    queue_dir.mkdir()
    _write_config(queue_dir, "p1_first_arrived.yaml", {"run_id": "p1_first_arrived"})
    time.sleep(0.01)
    _write_config(queue_dir, "p0_arrived_later.yaml", {"run_id": "p0_arrived_later"})

    seen = []

    def recording_executor(config):
        seen.append(config["run_id"])
        return _fake_executor_ok(config)

    monkeypatch.setattr(runner.registry, "append", lambda record, **kw: None)

    runner.process_one(queue_dir, recording_executor)

    assert seen == ["p0_arrived_later"]  # p0_ outranks p1_ regardless of arrival time


def test_fifo_within_same_priority(tmp_path, monkeypatch):
    queue_dir = tmp_path / "queue"
    queue_dir.mkdir()
    _write_config(queue_dir, "p1_older.yaml", {"run_id": "p1_older"})
    time.sleep(0.01)
    _write_config(queue_dir, "p1_newer.yaml", {"run_id": "p1_newer"})

    monkeypatch.setattr(runner.registry, "append", lambda record, **kw: None)

    result = runner.process_one(queue_dir, _fake_executor_ok)

    assert result["config"] == "p1_older.yaml"


def test_successful_run_moves_config_to_done_and_appends(tmp_path, monkeypatch):
    queue_dir = tmp_path / "queue"
    queue_dir.mkdir()
    _write_config(queue_dir, "p1_run.yaml", {"run_id": "p1_run"})

    appended = []
    monkeypatch.setattr(runner.registry, "append", lambda record, **kw: appended.append(record))

    result = runner.process_one(queue_dir, _fake_executor_ok)

    assert result["status"] == "ok"
    assert not (queue_dir / "p1_run.yaml").exists()
    assert (queue_dir / "done" / "p1_run.yaml").exists()
    assert len(appended) == 1
    assert appended[0]["run_id"] == "p1_run"


def test_failed_run_moves_config_to_failed_and_does_not_raise(tmp_path):
    queue_dir = tmp_path / "queue"
    queue_dir.mkdir()
    _write_config(queue_dir, "p1_bad.yaml", {"run_id": "p1_bad"})

    def broken_executor(config):
        raise RuntimeError("simulated training failure")

    result = runner.process_one(queue_dir, broken_executor)

    assert result["status"] == "failed"
    assert not (queue_dir / "p1_bad.yaml").exists()
    assert (queue_dir / "failed" / "p1_bad.yaml").exists()
    assert "simulated training failure" in (queue_dir / "failed" / "p1_bad.error.txt").read_text()


def test_empty_queue_returns_empty_status(tmp_path):
    queue_dir = tmp_path / "queue"
    queue_dir.mkdir()

    result = runner.process_one(queue_dir, _fake_executor_ok)

    assert result == {"status": "empty"}


def test_main_stops_after_one_when_once_true(tmp_path, monkeypatch):
    queue_dir = tmp_path / "queue"
    queue_dir.mkdir()
    _write_config(queue_dir, "p1_a.yaml", {"run_id": "p1_a"})
    _write_config(queue_dir, "p1_b.yaml", {"run_id": "p1_b"})

    processed = []
    monkeypatch.setattr(runner.registry, "append", lambda record, **kw: processed.append(record["run_id"]))

    result = runner.main(queue_dir=queue_dir, executor=_fake_executor_ok, once=True)

    assert result["status"] == "ok"
    assert len(processed) == 1
