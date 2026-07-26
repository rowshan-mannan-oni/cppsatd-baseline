"""Re-derive the ETF/HTF candidate flag and compute the §3.1 keyword ceiling.

Owner: Rowshan. Week 0, items 2 and 5.

    python scripts/derive_candidates.py            # manual set only
    python scripts/derive_candidates.py --full     # also scan cppsatd.csv (531,367)

Writes:
    data/candidates.csv     (projectname, comment_id, etf, htf, candidate) -- the T1b
                            membership list. splits.py reads this; it is the only source
                            of truth for which rows are candidates, because the CSV ships
                            no candidate flag (COUNTS.md §3).
    data/CEILING_STATS.json Table 1's confusion matrices and the reproduction deltas.

The ceiling is the paper's §3.1 argument in one table: the dataset's positive class was
*defined* by these patterns, so their recall on it is ~1.0 by construction and full-set
detection F1 measures the construction, not learning.
"""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.candidates import (  # noqa: E402
    N_ETF_PATTERNS,
    N_HTF_PATTERNS,
    candidate_flags,
    compile_htf,
    load_etf_patterns,
    load_htf_keywords,
)
from src.data import load_manual  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MANUAL_CSV = ROOT / "data" / "raw" / "manual_annotations.csv"
FULL_CSV = ROOT / "data" / "raw" / "cppsatd.csv"
OUT_FLAGS = ROOT / "data" / "candidates.csv"
OUT_JSON = ROOT / "data" / "CEILING_STATS.json"

NON_SATD = "NON-SATD"

# Published in the descriptor / plan. Anything we compute is compared against these.
PUBLISHED = {
    "n_total_comments": 531367,
    "n_manual": 35098,
    "n_candidates": 18973,
    "n_etf": 13739,
    "n_htf": 5234,
    "n_non_candidates": 16125,
    "tp": 13044,
    "fp": 5929,
    "fn": 25,
    "tn": 16100,
}


def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return {"precision": round(p, 4), "recall": round(r, 4), "f1": round(f, 4)}


def confusion(satd, candidate):
    tp = int((satd & candidate).sum())
    fp = int((~satd & candidate).sum())
    fn = int((satd & ~candidate).sum())
    tn = int((~satd & ~candidate).sum())
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn, **prf(tp, fp, fn)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--full", action="store_true", help="also scan cppsatd.csv (slow)")
    args = ap.parse_args()

    etf_patterns = load_etf_patterns()
    htf_keywords = load_htf_keywords()
    compiled, dropped = compile_htf(htf_keywords)
    assert len(etf_patterns) == N_ETF_PATTERNS, len(etf_patterns)
    assert len(htf_keywords) == N_HTF_PATTERNS, len(htf_keywords)

    stats = {
        "patterns": {
            "n_etf": len(etf_patterns),
            "n_htf": len(htf_keywords),
            "n_htf_compiled": len(compiled),
            "n_htf_dropped_uncompilable": len(dropped),
            "htf_dropped": dropped,
        },
        "published": PUBLISHED,
    }

    df = load_manual(MANUAL_CSV).reset_index(drop=True)
    df = pd.concat([df, candidate_flags(df["commenttext"].values)], axis=1)
    satd = (df["manual_annotation"] != NON_SATD).values

    stats["manual"] = {
        "n_rows": int(len(df)),
        "n_etf": int(df["etf"].sum()),
        "n_htf": int(df["htf"].sum()),
        "n_candidates": int(df["candidate"].sum()),
        "n_non_candidates": int((~df["candidate"]).sum()),
        "delta_etf": int(df["etf"].sum()) - PUBLISHED["n_etf"],
        "delta_htf": int(df["htf"].sum()) - PUBLISHED["n_htf"],
        "delta_candidates": int(df["candidate"].sum()) - PUBLISHED["n_candidates"],
    }

    # Table 1, row 1: the patterns as a detector on the full 35,098-row manual set.
    stats["ceiling_t1"] = confusion(satd, df["candidate"].values)
    # Table 1, row 2: the same numbers the descriptor's own partition implies.
    stats["ceiling_t1_published"] = {
        **{k: PUBLISHED[k] for k in ("tp", "fp", "fn", "tn")},
        **prf(PUBLISHED["tp"], PUBLISHED["fp"], PUBLISHED["fn"]),
    }
    # Table 1, row 3: on T1b every row is a candidate, so the detector predicts
    # positive everywhere -- recall is exactly 1.0 and precision is the base rate.
    cand = df[df["candidate"]]
    cand_satd = (cand["manual_annotation"] != NON_SATD).values
    tp_b, fp_b = int(cand_satd.sum()), int((~cand_satd).sum())
    stats["ceiling_t1b"] = {
        "tp": tp_b, "fp": fp_b, "fn": 0, "tn": 0,
        **prf(tp_b, fp_b, 0),
        "note": "degenerate by construction: every T1b row is a keyword match",
    }

    # The 25 non-candidate SATD -- the FN column, and the 13,044/13,069 delta.
    fn_rows = df[satd & ~df["candidate"]]
    stats["false_negatives"] = {
        "n": int(len(fn_rows)),
        "by_class": dict(sorted(Counter(fn_rows["manual_annotation"]).items())),
        "by_project": dict(sorted(Counter(fn_rows["projectname"]).items())),
    }

    # Per-project, for the LOPO discussion.
    stats["by_project"] = {
        proj: {
            "n_rows": int(len(g)),
            "n_candidates": int(g["candidate"].sum()),
            "n_etf": int(g["etf"].sum()),
            "n_htf": int(g["htf"].sum()),
        }
        for proj, g in df.groupby("projectname")
    }

    df[["projectname", "comment_id", "etf", "htf", "candidate"]].to_csv(
        OUT_FLAGS, index=False
    )
    print(f"wrote {OUT_FLAGS}  ({len(df)} rows)")

    if args.full:
        full = pd.read_csv(FULL_CSV, dtype=str, keep_default_na=False, na_values=[])
        ff = candidate_flags(full["commenttext"].values)
        stats["full_corpus"] = {
            "n_rows": int(len(full)),
            "n_rows_published": PUBLISHED["n_total_comments"],
            "n_etf": int(ff["etf"].sum()),
            "n_htf": int(ff["htf"].sum()),
            "n_candidates": int(ff["candidate"].sum()),
            "delta_candidates": int(ff["candidate"].sum()) - PUBLISHED["n_candidates"],
        }

    OUT_JSON.write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(json.dumps(stats, indent=2))
    print(f"\nwrote {OUT_JSON}")


if __name__ == "__main__":
    main()
