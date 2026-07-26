"""Split generation. Run ONCE at W0, then never again (§6 rule 4).

Owner: Rowshan. Blocking for both teammates.

    python -m src.splits            # writes data/splits/, refuses to clobber
    python -m src.splits --force    # only if you have decided to re-freeze

Emits committed JSON row-id lists to data/splits/:
  t1_strat_{train,val,test}.json    70/15/15 stratified on binary label, 35,098 rows
  t1b_strat_{train,val,test}.json   the candidate rows of the T1 split -- see NESTING
  t2_folds.json                     stratified 10-fold on the 13,069 SATD rows, 5-class
  lopo_{project}.json               five leave-one-project-out configurations
  MANIFEST.json                     input hash + per-file hashes; this is what makes
                                    "the splits are frozen" a checkable claim

ROW ID. Every list holds the zero-based row index into `manual_annotations.csv`, as
SCHEMA.md §2 recommends. `(projectname, comment_id)` is carried alongside in a `key_map`
for human readability. `comment_id` alone is NOT a key -- ids restart per project and
2,144 of them repeat.

LINE ENDINGS. Every file is written with an explicit `\\n` newline, and the manifest
hashes those bytes. Without that, `write_text` emits CRLF on Windows, git normalises to
LF in the index per .gitattributes, and the manifest check fails on the Linux GPU server
the moment anyone checks out the repo there.

DEDUP-AWARENESS. 18.10% of rows sit in an exact-duplicate group and 12.82% are removable
duplicates (DEDUP_REPORT.md), both far over the 5% threshold, so risk R1 has fired. Every
split here is group-aware: the grouping key is `src.data.normalise_comment(commenttext)`
-- the same function the dedup analysis calls, so the dedup boundary and the split
boundary cannot drift apart -- and `StratifiedGroupKFold` keeps every group whole on one
side. The 42 normalised groups that carry more than one label are therefore also whole,
which is the only reason a conflicting-label group cannot leak.

NESTING. T1b is the candidate subset of the *same* assignment as T1, not an independently
drawn 70/15/15. The plan asked for an independent split; this is a deliberate deviation
and it is Rowshan's call. §3.1's whole argument is that full-set detection (T1) flatters
a model relative to candidate-only detection (T1b). If those two numbers came from two
differently drawn test sets, a reviewer could attribute the gap to the draw. Nested, the
T1b test set is exactly the candidate rows of the T1 test set, so the comparison is
within one test set and the gap can only be the task. The cost is that T1b's realised
proportions are near, not exactly, 70/15/15; the realised numbers are recorded in each
file and in MANIFEST.json.

LOPO AND CROSS-PROJECT DUPLICATES. LOPO partitions by project by definition, so it cannot
also be group-aware: 69 normalised duplicate groups (556 rows) span projects. Rather than
break either constraint silently, each lopo file carries both `test` and `test_clean`,
the latter dropping test rows whose group also occurs in the training projects. Report
`test_clean` as primary and the pair as a measure of how much cross-project boilerplate
is doing the work.

If a split ever has to change it gets a NEW NAME and every affected run is re-executed.
"""

import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.data import ALL_LABELS, NON_SATD_LABEL, load_manual, normalise_comment  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MANUAL_CSV = ROOT / "data" / "raw" / "manual_annotations.csv"
CANDIDATES_CSV = ROOT / "data" / "candidates.csv"
OUT_DIR = ROOT / "data" / "splits"

SEEDS = (13, 42, 1337)
SPLIT_SEED = 42

# 20 folds of ~5% each: 14 train / 3 val / 3 test == 70/15/15.
N_T1_FOLDS = 20
T1_TEST_FOLDS = (0, 1, 2)
T1_VAL_FOLDS = (3, 4, 5)

N_T2_FOLDS = 10

PROVENANCE = {
    "grouping_key": "src.data.normalise_comment(commenttext)",
    "row_id": "zero-based row index into manual_annotations.csv",
    "splitter": "sklearn.model_selection.StratifiedGroupKFold",
    "seed": SPLIT_SEED,
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def dump_json(path, payload):
    """Always LF, so the hash survives a checkout on the Linux server."""
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(payload, fh, indent=2)
        fh.write("\n")


def class_counts(labels):
    c = Counter(labels)
    return {lab: int(c.get(lab, 0)) for lab in ALL_LABELS if c.get(lab, 0) or lab in c}


def summarise(df, ids):
    sub = df.loc[list(ids)]
    return {
        "n": int(len(sub)),
        "pct": round(100.0 * len(sub) / len(df), 2),
        "n_groups": int(sub["group"].nunique()),
        "n_satd": int((sub["manual_annotation"] != NON_SATD_LABEL).sum()),
        "class_counts": class_counts(sub["manual_annotation"]),
        "project_counts": {k: int(v) for k, v in sub["projectname"].value_counts().items()},
    }


def write(path, payload):
    dump_json(path, payload)
    print(f"  wrote {path.name}  n={payload.get('summary', {}).get('n', '-')}")


def load_frame():
    df = load_manual(MANUAL_CSV).reset_index(drop=True)
    df["row_id"] = np.arange(len(df))
    df["group"] = pd.factorize(
        pd.Series([normalise_comment(t) for t in df["commenttext"]])
    )[0]
    df["satd"] = (df["manual_annotation"] != NON_SATD_LABEL).astype(int)

    if not CANDIDATES_CSV.exists():
        raise SystemExit(
            f"{CANDIDATES_CSV} missing -- run scripts/derive_candidates.py first. "
            "The CSV ships no candidate flag, so T1b cannot be built without it."
        )
    cand = pd.read_csv(CANDIDATES_CSV, dtype={"comment_id": str})
    if len(cand) != len(df):
        raise SystemExit(f"candidates.csv has {len(cand)} rows, expected {len(df)}")
    # candidates.csv is emitted in row order by derive_candidates.py; assert the keys
    # line up rather than trusting that.
    if not (cand["projectname"].values == df["projectname"].values).all():
        raise SystemExit("candidates.csv is not aligned with manual_annotations.csv")
    df["candidate"] = cand["candidate"].values
    return df


def fold_assignment(df, mask, y, n_splits, seed):
    """Fold index per row for the masked subset; -1 elsewhere."""
    sub = df[mask]
    folds = np.full(len(df), -1, dtype=int)
    skf = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)
    for k, (_, test_idx) in enumerate(skf.split(sub, y[mask], groups=sub["group"])):
        folds[sub.index.values[test_idx]] = k
    return folds


def build_t1(df):
    folds = fold_assignment(df, np.ones(len(df), bool), df["satd"].values, N_T1_FOLDS, SPLIT_SEED)
    df["t1_fold"] = folds
    test = df.index[np.isin(folds, T1_TEST_FOLDS)]
    val = df.index[np.isin(folds, T1_VAL_FOLDS)]
    train = df.index[~np.isin(folds, T1_TEST_FOLDS + T1_VAL_FOLDS)]
    return {"train": train, "val": val, "test": test}


def check_disjoint_and_grouped(df, parts, name):
    """The two properties that make a split worth freezing."""
    seen = set()
    for part, ids in parts.items():
        ids = set(map(int, ids))
        if seen & ids:
            raise SystemExit(f"{name}: {len(seen & ids)} rows in two parts")
        seen |= ids
    groups = {part: set(df.loc[list(ids), "group"]) for part, ids in parts.items()}
    for a in parts:
        for b in parts:
            if a < b and groups[a] & groups[b]:
                raise SystemExit(
                    f"{name}: {len(groups[a] & groups[b])} duplicate groups span {a}/{b} "
                    "-- this is exactly the R1 leakage the split exists to prevent"
                )
    print(f"  {name}: disjoint OK, group-clean OK ({len(seen)} rows)")


def key_map(df, ids):
    return [[df.at[i, "projectname"], df.at[i, "comment_id"]] for i in ids]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="overwrite frozen splits")
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    existing = sorted(p.name for p in OUT_DIR.glob("*.json"))
    if existing and not args.force:
        raise SystemExit(
            f"data/splits/ already holds {existing}. Splits are frozen at G0 (§6 rule 4); "
            "a changed split needs a NEW NAME and every affected run re-executed. "
            "Pass --force only if you have decided to re-freeze."
        )

    df = load_frame()
    print(f"loaded {len(df)} rows, {df['group'].nunique()} duplicate-groups")

    meta = dict(PROVENANCE)
    meta["input_sha256"] = sha256(MANUAL_CSV)
    meta["n_rows"] = int(len(df))
    manifest = {"provenance": meta, "splits": {}}

    # ---- T1 -------------------------------------------------------------------
    t1 = build_t1(df)
    check_disjoint_and_grouped(df, t1, "t1")
    for part, ids in t1.items():
        ids = sorted(int(i) for i in ids)
        payload = {
            "task": "T1",
            "part": part,
            "description": "full manual set, binary SATD detection",
            "provenance": meta,
            "summary": summarise(df, ids),
            "row_ids": ids,
            "key_map": key_map(df, ids),
        }
        write(OUT_DIR / f"t1_strat_{part}.json", payload)
        manifest["splits"][f"t1_strat_{part}"] = payload["summary"]

    # ---- T1b: the candidate rows of the same assignment -------------------------
    t1b = {p: [i for i in ids if df.at[i, "candidate"]] for p, ids in t1.items()}
    check_disjoint_and_grouped(df, t1b, "t1b")
    for part, ids in t1b.items():
        ids = sorted(int(i) for i in ids)
        summary = summarise(df, ids)
        summary["pct_of_candidates"] = round(
            100.0 * len(ids) / int(df["candidate"].sum()), 2
        )
        payload = {
            "task": "T1b",
            "part": part,
            "description": (
                "ETF/HTF candidate rows only, nested inside the T1 assignment "
                "(see src/splits.py NESTING). Candidate flag re-derived by "
                "scripts/derive_candidates.py; the CSV ships none."
            ),
            "provenance": meta,
            "summary": summary,
            "row_ids": ids,
            "key_map": key_map(df, ids),
        }
        write(OUT_DIR / f"t1b_strat_{part}.json", payload)
        manifest["splits"][f"t1b_strat_{part}"] = summary

    # ---- T2: 10-fold on the SATD rows ------------------------------------------
    satd_mask = df["satd"].values.astype(bool)
    y5 = df["manual_annotation"].values
    chosen_seed, folds = None, None
    for seed in (SPLIT_SEED, *[s for s in SEEDS if s != SPLIT_SEED]):
        f = fold_assignment(df, satd_mask, y5, N_T2_FOLDS, seed)
        per_fold_doc = [
            int(((f == k) & (y5 == "DOCUMENTATION")).sum()) for k in range(N_T2_FOLDS)
        ]
        if min(per_fold_doc) >= 1:
            chosen_seed, folds = seed, f
            print(f"  t2: seed {seed} gives Documentation per fold {per_fold_doc}")
            break
        print(f"  t2: seed {seed} rejected, Documentation per fold {per_fold_doc}")
    if folds is None:
        raise SystemExit(
            "no seed in SEEDS put >=1 Documentation example in all 10 folds; "
            "re-stratify or reduce N_T2_FOLDS before freezing"
        )

    fold_ids = {k: sorted(int(i) for i in df.index[folds == k]) for k in range(N_T2_FOLDS)}
    check_disjoint_and_grouped(df, fold_ids, "t2")
    t2 = {
        "task": "T2",
        "description": (
            "stratified group 10-fold on all 13,069 SATD rows, 5-class. Uses 13,069 "
            "not 13,044: excluding the 25 SATD the keywords missed would bias the "
            "class distribution (COUNTS.md §2)."
        ),
        "provenance": {**meta, "seed": chosen_seed, "n_folds": N_T2_FOLDS},
        "summary": {
            "n": int(satd_mask.sum()),
            "n_folds": N_T2_FOLDS,
            "class_counts": class_counts(y5[satd_mask]),
        },
        "folds": [
            {"fold": k, "n": len(ids), "class_counts": class_counts(y5[ids]),
             "n_groups": int(df.loc[ids, "group"].nunique()), "row_ids": ids}
            for k, ids in fold_ids.items()
        ],
        "key_map": {str(k): key_map(df, ids) for k, ids in fold_ids.items()},
    }
    write(OUT_DIR / "t2_folds.json", t2)
    manifest["splits"]["t2_folds"] = {
        "n": t2["summary"]["n"],
        "per_fold_class_counts": [f["class_counts"] for f in t2["folds"]],
    }

    # ---- LOPO ------------------------------------------------------------------
    for proj in sorted(df["projectname"].unique()):
        test = df.index[df["projectname"] == proj]
        train = df.index[df["projectname"] != proj]
        train_groups = set(df.loc[train, "group"])
        clean = [int(i) for i in test if df.at[i, "group"] not in train_groups]
        leaked = len(test) - len(clean)
        payload = {
            "task": "LOPO",
            "held_out_project": proj,
            "description": (
                "leave-one-project-out. `test` is the project partition; `test_clean` "
                "drops rows whose duplicate group also occurs in the training projects. "
                "Report test_clean as primary (see src/splits.py LOPO)."
            ),
            "provenance": meta,
            "summary": {
                "train": summarise(df, sorted(int(i) for i in train)),
                "test": summarise(df, sorted(int(i) for i in test)),
                "test_clean": summarise(df, clean),
                "n_leaked_rows": int(leaked),
                "pct_leaked": round(100.0 * leaked / len(test), 2),
            },
            "train_row_ids": sorted(int(i) for i in train),
            "test_row_ids": sorted(int(i) for i in test),
            "test_clean_row_ids": sorted(clean),
        }
        doc = payload["summary"]["test"]["class_counts"].get("DOCUMENTATION", 0)
        if doc == 0:
            payload["warning"] = (
                "zero Documentation examples in this test fold. Documentation F1 is "
                "UNDEFINED here, not zero. Report macro-F1 over the classes present and "
                "say so, or use the no-Documentation variant (COUNTS.md §5)."
            )
        write(OUT_DIR / f"lopo_{proj}.json", payload)
        manifest["splits"][f"lopo_{proj}"] = payload["summary"]

    for path in sorted(OUT_DIR.glob("*.json")):
        manifest.setdefault("file_sha256", {})[path.name] = sha256(path)
    dump_json(OUT_DIR / "MANIFEST.json", manifest)
    print(f"\nwrote {OUT_DIR / 'MANIFEST.json'}\nSPLITS FROZEN.")


if __name__ == "__main__":
    main()
