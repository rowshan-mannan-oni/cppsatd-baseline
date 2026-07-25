"""Append-only run registry. The single source of truth (§6 rule 2).

Owner: Hamim. Week 0.

A run that is not in runs/results.csv did not happen. Nothing hand-edits that file.

Columns (fixed -- adding one means migrating the file, not appending a stray field):
    run_id, timestamp, task, model, context, imbalance, split, seed,
    macro_f1, macro_f1_no_doc, per_class_f1_json, per_class_p_json,
    per_class_r_json, mcc, accuracy, config_hash, git_sha, wall_clock_s,
    predictions_path

config_hash and git_sha exist so that any row can be traced back to the exact config
and commit that produced it. Refuse to append a row with a dirty working tree, or
record the dirty state explicitly -- an untraceable number is worse than a missing one.

The dirty-tree check is scoped to src/, configs/, and scripts/ -- the only paths that
can change a run's result. Progress trackers and paper prose change constantly and must
not block an append.
"""

import csv
import subprocess
from datetime import datetime, timezone
from pathlib import Path

COLUMNS = (
    "run_id",
    "timestamp",
    "task",
    "model",
    "context",
    "imbalance",
    "split",
    "seed",
    "macro_f1",
    "macro_f1_no_doc",
    "per_class_f1_json",
    "per_class_p_json",
    "per_class_r_json",
    "mcc",
    "accuracy",
    "config_hash",
    "git_sha",
    "wall_clock_s",
    "predictions_path",
)

AUTO_FILLED_COLUMNS = ("timestamp", "git_sha")

REPO_ROOT = Path(__file__).resolve().parents[1]
RESULTS_PATH = REPO_ROOT / "runs" / "results.csv"
DIRTY_CHECK_PATHS = ("src", "configs", "scripts")


def current_git_sha():
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True
    ).strip()


def is_dirty(paths=DIRTY_CHECK_PATHS):
    """True if src/, configs/, or scripts/ have uncommitted changes (tracked or not)."""
    output = subprocess.check_output(
        ["git", "status", "--porcelain", "--", *paths], cwd=REPO_ROOT, text=True
    )
    return bool(output.strip())


def append(record, *, results_path=RESULTS_PATH, allow_dirty=False):
    """Append one row to the registry.

    `record` must supply every column in COLUMNS except `timestamp` and `git_sha`,
    which are filled in automatically when absent.
    """
    required = set(COLUMNS) - set(AUTO_FILLED_COLUMNS)
    missing = required - set(record)
    if missing:
        raise ValueError(f"record missing required columns: {sorted(missing)}")
    unknown = set(record) - set(COLUMNS)
    if unknown:
        raise ValueError(f"record has unknown columns: {sorted(unknown)}")

    if not allow_dirty and is_dirty():
        raise RuntimeError(
            "refusing to append: src/, configs/, or scripts/ has uncommitted changes "
            "(pass allow_dirty=True to override, or record the dirty state explicitly)"
        )

    row = dict(record)
    row.setdefault("timestamp", datetime.now(timezone.utc).isoformat())
    row.setdefault("git_sha", current_git_sha())

    results_path = Path(results_path)
    file_exists = results_path.exists() and results_path.stat().st_size > 0
    results_path.parent.mkdir(parents=True, exist_ok=True)
    with open(results_path, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)
