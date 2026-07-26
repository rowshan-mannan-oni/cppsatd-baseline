"""Integrity assertions on the frozen splits.

These run against the committed data/splits/*.json, not against a regeneration. That is
the point: they check what the team will actually train on. Hamim's W1 split-integrity
checks should import from here rather than reimplement.
"""

import hashlib
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SPLITS = ROOT / "data" / "splits"
MANIFEST = SPLITS / "MANIFEST.json"
MANUAL_CSV = ROOT / "data" / "raw" / "manual_annotations.csv"

needs_splits = pytest.mark.skipif(not MANIFEST.exists(), reason="splits not frozen yet")

pytestmark = needs_splits


def load(name):
    return json.loads((SPLITS / name).read_text(encoding="utf-8"))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def t1_parts():
    return {p: load(f"t1_strat_{p}.json") for p in ("train", "val", "test")}


def t1b_parts():
    return {p: load(f"t1b_strat_{p}.json") for p in ("train", "val", "test")}


def test_manifest_hashes_match_the_files_on_disk():
    """`splits frozen` is only a claim if something checks it."""
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    for name, digest in manifest["file_sha256"].items():
        if name == "MANIFEST.json":
            continue
        assert sha256(SPLITS / name) == digest, f"{name} changed after freezing"


def test_manifest_pins_the_input_csv():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert len(manifest["provenance"]["input_sha256"]) == 64
    assert manifest["provenance"]["n_rows"] == 35098
    if MANUAL_CSV.exists():
        assert sha256(MANUAL_CSV) == manifest["provenance"]["input_sha256"]


def test_t1_covers_every_row_exactly_once():
    ids = [i for part in t1_parts().values() for i in part["row_ids"]]
    assert len(ids) == 35098
    assert len(set(ids)) == 35098
    assert set(ids) == set(range(35098))


@pytest.mark.parametrize("parts_fn,name", [(t1_parts, "t1"), (t1b_parts, "t1b")])
def test_parts_are_disjoint(parts_fn, name):
    parts = parts_fn()
    seen = set()
    for part in parts.values():
        ids = set(part["row_ids"])
        assert not (seen & ids), f"{name}: rows in two parts"
        seen |= ids


def test_t1b_is_nested_inside_t1():
    """The nesting is what makes the T1-vs-T1b gap attributable to the task, not the draw."""
    t1, t1b = t1_parts(), t1b_parts()
    for part in ("train", "val", "test"):
        assert set(t1b[part]["row_ids"]) <= set(t1[part]["row_ids"])


def test_t1b_holds_only_candidates_and_all_of_them():
    total = sum(len(p["row_ids"]) for p in t1b_parts().values())
    assert total == 19204


def test_t1_proportions_are_near_70_15_15():
    """Group-awareness costs some precision here; it must not cost a lot."""
    t1 = t1_parts()
    assert t1["train"]["summary"]["pct"] == pytest.approx(70, abs=3)
    assert t1["val"]["summary"]["pct"] == pytest.approx(15, abs=3)
    assert t1["test"]["summary"]["pct"] == pytest.approx(15, abs=3)


def test_every_t2_fold_has_at_least_one_documentation_example():
    """46 examples over 10 folds. A zero-example fold makes macro-F1 undefined."""
    t2 = load("t2_folds.json")
    assert len(t2["folds"]) == 10
    for fold in t2["folds"]:
        assert fold["class_counts"].get("DOCUMENTATION", 0) >= 1, fold["fold"]


def test_t2_covers_all_satd_rows_once():
    t2 = load("t2_folds.json")
    ids = [i for fold in t2["folds"] for i in fold["row_ids"]]
    assert len(ids) == len(set(ids)) == 13069


def test_t2_class_totals_match_the_verified_counts():
    t2 = load("t2_folds.json")
    assert t2["summary"]["class_counts"] == {
        "DESIGN/CODE": 8242,
        "REQUIREMENT": 3917,
        "DEFECT": 442,
        "TEST": 422,
        "DOCUMENTATION": 46,
    }


@pytest.mark.parametrize(
    "project", ["bitcoin", "godot", "react-native", "swift", "tensorflow"]
)
def test_lopo_partitions_the_whole_set_by_project(project):
    lopo = load(f"lopo_{project}.json")
    train, test = set(lopo["train_row_ids"]), set(lopo["test_row_ids"])
    assert not train & test
    assert len(train | test) == 35098
    assert set(lopo["test_clean_row_ids"]) <= test


def test_lopo_bitcoin_carries_the_zero_documentation_warning():
    """Silently averaging over an undefined class is the failure mode this guards."""
    lopo = load("lopo_bitcoin.json")
    assert lopo["summary"]["test"]["class_counts"].get("DOCUMENTATION", 0) == 0
    assert "warning" in lopo
    assert "UNDEFINED" in lopo["warning"]


def test_lopo_cross_project_leakage_is_recorded_for_every_fold():
    for project in ("bitcoin", "godot", "react-native", "swift", "tensorflow"):
        s = load(f"lopo_{project}.json")["summary"]
        assert s["n_leaked_rows"] >= 0
        assert s["test_clean"]["n"] + s["n_leaked_rows"] == s["test"]["n"]
