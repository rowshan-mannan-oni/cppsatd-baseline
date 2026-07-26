"""Duplicate analysis. Fills data/DEDUP_REPORT.md.

Owner: Rowshan. Week 0, item 3 -- and a hard prerequisite for splits.py: if the exact
duplicate rate clears 5%, every duplicate group has to land entirely on one side of every
split or six weeks of numbers are inflated (risk R1).

    python scripts/dedup_report.py        # -> data/DEDUP_STATS.json

Normalisation is `src.data.normalise_comment`, the same function splits.py calls. That
is deliberate and load-bearing: if the dedup boundary and the split boundary are computed
by two different functions they drift apart and the leakage comes back silently.
"""

import json
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.candidates import candidate_flags  # noqa: E402
from src.data import load_manual, normalise_comment  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MANUAL_CSV = ROOT / "data" / "raw" / "manual_annotations.csv"
OUT_JSON = ROOT / "data" / "DEDUP_STATS.json"

NON_SATD = "NON-SATD"


def group_stats(texts):
    """Duplicate-group statistics for one keying of one row subset."""
    counts = Counter(texts)
    dup = {t: n for t, n in counts.items() if n > 1}
    rows_in_groups = sum(dup.values())
    return {
        "n_rows": len(texts),
        "n_groups": len(dup),
        "rows_in_groups": rows_in_groups,
        "rows_removable": rows_in_groups - len(dup),  # keep one representative each
        "pct_rows_in_groups": round(100.0 * rows_in_groups / len(texts), 2) if texts else 0.0,
    }


def conflicts(df, key):
    """Duplicate groups whose members do not all carry the same label."""
    binary, five, examples = 0, 0, []
    rows_binary, rows_five = 0, 0
    for _, g in df.groupby(key, sort=False):
        if len(g) < 2:
            continue
        labels = set(g["manual_annotation"])
        if len(labels) == 1:
            continue
        is_satd = {lab != NON_SATD for lab in labels}
        if len(is_satd) > 1:
            binary += 1
            rows_binary += len(g)
        satd_types = {lab for lab in labels if lab != NON_SATD}
        if len(satd_types) > 1:
            five += 1
            rows_five += len(g)
        examples.append(
            {
                "text": g["commenttext"].iloc[0][:160],
                "n_rows": int(len(g)),
                "labels": dict(sorted(Counter(g["manual_annotation"]).items())),
                "projects": sorted(set(g["projectname"])),
                "binary_conflict": len(is_satd) > 1,
            }
        )
    examples.sort(key=lambda e: (-e["n_rows"], e["text"]))
    return {
        "groups_binary_conflict": binary,
        "rows_binary_conflict": rows_binary,
        "groups_five_class_conflict": five,
        "rows_five_class_conflict": rows_five,
        "examples": examples[:25],
    }


def cross_project(df, key):
    """Duplicate groups whose rows span more than one project."""
    n_groups, n_rows = 0, 0
    for _, g in df.groupby(key, sort=False):
        if len(g) > 1 and g["projectname"].nunique() > 1:
            n_groups += 1
            n_rows += len(g)
    return {"n_groups": n_groups, "n_rows": n_rows,
            "pct_of_set": round(100.0 * n_rows / len(df), 2)}


def top_groups(df, key, n=10):
    sizes = df.groupby(key, sort=False).size().sort_values(ascending=False)
    out = []
    for value, size in sizes.head(n).items():
        g = df[df[key] == value]
        out.append(
            {
                "count": int(size),
                "projects": sorted(set(g["projectname"])),
                "labels": dict(sorted(Counter(g["manual_annotation"]).items())),
                "text": g["commenttext"].iloc[0][:200].replace("\n", " \\n "),
            }
        )
    return out


def main():
    df = load_manual(MANUAL_CSV).reset_index(drop=True)
    df = pd.concat([df, candidate_flags(df["commenttext"].values)], axis=1)
    df["norm"] = [normalise_comment(t) for t in df["commenttext"]]
    df["satd"] = df["manual_annotation"] != NON_SATD

    subsets = {
        "manual": df,
        "candidates": df[df["candidate"]],
        "satd": df[df["satd"]],
        "non_satd": df[~df["satd"]],
    }

    stats = {"n_rows": int(len(df)), "exact": {}, "normalised": {}}
    for name, sub in subsets.items():
        stats["exact"][name] = group_stats(list(sub["commenttext"]))
        stats["normalised"][name] = group_stats(list(sub["norm"]))

    stats["exact"]["cross_project"] = cross_project(df, "commenttext")
    stats["normalised"]["cross_project"] = cross_project(df, "norm")
    stats["exact"]["top_groups"] = top_groups(df, "commenttext")
    stats["normalised"]["top_groups"] = top_groups(df, "norm")
    stats["exact"]["conflicts"] = conflicts(df, "commenttext")
    stats["normalised"]["conflicts"] = conflicts(df, "norm")

    # Denominators under the chosen policy: keep every row, split by normalised group.
    stats["policy"] = {
        "grouping_key": "src.data.normalise_comment(commenttext)",
        "n_groups_manual": int(df["norm"].nunique()),
        "n_groups_candidates": int(df.loc[df["candidate"], "norm"].nunique()),
        "n_groups_satd": int(df.loc[df["satd"], "norm"].nunique()),
        "largest_group_rows": int(df["norm"].value_counts().iloc[0]),
        "largest_group_pct": round(100.0 * df["norm"].value_counts().iloc[0] / len(df), 2),
    }

    OUT_JSON.write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in stats.items() if k != "policy"}, indent=2)[:4000])
    print("\npolicy:", json.dumps(stats["policy"], indent=2))
    print(f"\nwrote {OUT_JSON}")


if __name__ == "__main__":
    main()
