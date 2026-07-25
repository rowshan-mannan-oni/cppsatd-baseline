"""Append-only run registry. The single source of truth (§6 rule 2).

Owner: Hamim. Week 0.

A run that is not in runs/results.csv did not happen. Nothing hand-edits that file.

Columns (fixed -- adding one means migrating the file, not appending a stray field):
    run_id, timestamp, task, model, context, imbalance, split, seed,
    macro_f1, per_class_f1_json, mcc, accuracy, config_hash, git_sha, wall_clock_s

config_hash and git_sha exist so that any row can be traced back to the exact config
and commit that produced it. Refuse to append a row with a dirty working tree, or
record the dirty state explicitly -- an untraceable number is worse than a missing one.
"""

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
    "per_class_f1_json",
    "mcc",
    "accuracy",
    "config_hash",
    "git_sha",
    "wall_clock_s",
)


def append(record):
    raise NotImplementedError
