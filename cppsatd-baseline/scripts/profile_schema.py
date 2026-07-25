"""Profile manual_annotations.csv -> the numbers behind data/SCHEMA.md.

Owner: Rowshan. W0 item 6. Blocking for both teammates.

Stage 1 (this script) needs no model and no network: fields, null/empty rates, label
strings, per-project breakdown, line/char distributions, and the containment checks.

Stage 2 (token distributions and per-condition truncation rates) needs the CodeBERT
tokenizer and lives in profile_tokens.py.

    python scripts/profile_schema.py

Writes data/SCHEMA_STATS.json and prints a human-readable report.
"""

import json
import re
from pathlib import Path

import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw" / "manual_annotations.csv"
OUT = Path(__file__).resolve().parents[1] / "data" / "SCHEMA_STATS.json"

CODE_FIELDS = ["preceding_code", "succeeding_code"]
PCTS = [0.5, 0.75, 0.9, 0.95, 0.99]


def n_lines(s):
    return 0 if not s else s.count("\n") + 1


def normalise_comment(text):
    """Lowercase, strip comment markers, collapse whitespace.

    The dedup analysis and splits.py must both call this, or the dedup boundary and
    the split boundary drift apart. Kept here until src/data.py is implemented.
    """
    if not isinstance(text, str):
        return ""
    t = text.replace("\r\n", "\n")
    t = re.sub(r"/\*+|\*+/", " ", t)          # /* */ and /** */
    t = re.sub(r"^\s*[*/]+", " ", t, flags=re.M)  # leading // /// //! * on each line
    t = re.sub(r"\s+", " ", t)
    return t.strip().lower()


def dist(series, label):
    """Percentile block for a numeric series."""
    d = {
        "mean": round(float(series.mean()), 2),
        "min": int(series.min()),
        "max": int(series.max()),
        "zero_pct": round(float((series == 0).mean() * 100), 2),
    }
    for p in PCTS:
        d[f"p{int(p * 100)}"] = int(series.quantile(p))
    return d


def main():
    df = pd.read_csv(RAW, dtype=str, keep_default_na=False, na_values=[])
    stats = {"source": RAW.name, "rows": len(df), "columns": list(df.columns)}

    print(f"=== {RAW.name} ===")
    print(f"rows: {len(df):,}   columns: {len(df.columns)}")
    print()

    # --- 1. fields, null/empty rates -------------------------------------
    print("--- fields ---")
    print(f"{'field':<20} {'empty':>10} {'empty%':>8} {'ws-only':>8} {'unique':>10}")
    fields = {}
    for c in df.columns:
        empty = int((df[c].str.strip() == "").sum())
        ws = int(((df[c] != "") & (df[c].str.strip() == "")).sum())
        uniq = int(df[c].nunique())
        fields[c] = {
            "empty": empty,
            "empty_pct": round(empty / len(df) * 100, 2),
            "whitespace_only": ws,
            "unique": uniq,
        }
        print(f"{c:<20} {empty:>10,} {empty / len(df) * 100:>7.2f}% {ws:>8,} {uniq:>10,}")
    stats["fields"] = fields
    print()

    # --- 2. label strings, exactly as they appear -------------------------
    print("--- manual_annotation (literal values) ---")
    vc = df["manual_annotation"].value_counts()
    labels = {}
    for k, v in vc.items():
        labels[k] = int(v)
        print(f"  {k!r:<24} {v:>8,}  {v / len(df) * 100:>5.2f}%")
    stats["labels"] = labels

    satd_mask = df["manual_annotation"] != "NON-SATD"
    stats["satd_rows"] = int(satd_mask.sum())
    stats["non_satd_rows"] = int((~satd_mask).sum())
    print(f"\n  SATD (any type): {satd_mask.sum():,}   NON-SATD: {(~satd_mask).sum():,}")

    types = vc.drop("NON-SATD", errors="ignore")
    if len(types) > 1:
        skew = types.max() / types.min()
        stats["class_skew"] = round(float(skew), 1)
        print(f"  skew (largest:smallest SATD type) = {skew:.1f}:1")
    print()

    # --- 3. per-project ---------------------------------------------------
    print("--- per project ---")
    proj = pd.crosstab(df["projectname"], df["manual_annotation"], margins=True)
    print(proj.to_string())
    stats["per_project"] = json.loads(proj.to_json())
    print()

    # --- 4. line/char distributions --------------------------------------
    print("--- size distributions (lines) ---")
    hdr = f"{'field':<18}{'mean':>8}{'p50':>7}{'p75':>7}{'p90':>7}{'p95':>7}{'p99':>7}{'max':>8}{'empty%':>8}"
    print(hdr)
    sizes = {}
    for c in ["commenttext"] + CODE_FIELDS:
        lines = df[c].map(n_lines)
        chars = df[c].str.len()
        sizes[c] = {"lines": dist(lines, c), "chars": dist(chars, c)}
        d = sizes[c]["lines"]
        print(
            f"{c:<18}{d['mean']:>8.1f}{d['p50']:>7}{d['p75']:>7}{d['p90']:>7}"
            f"{d['p95']:>7}{d['p99']:>7}{d['max']:>8}{d['zero_pct']:>7.1f}%"
        )
    stats["sizes"] = sizes
    print()

    # --- 5. THE ASYMMETRY CHECK (contribution C3 depends on this) ---------
    print("--- directional asymmetry: preceding vs succeeding ---")
    pre_empty = (df["preceding_code"].str.strip() == "").mean() * 100
    suc_empty = (df["succeeding_code"].str.strip() == "").mean() * 100
    pre_lines = df["preceding_code"].map(n_lines)
    suc_lines = df["succeeding_code"].map(n_lines)
    both_empty = ((df["preceding_code"].str.strip() == "") & (df["succeeding_code"].str.strip() == "")).mean() * 100
    stats["asymmetry"] = {
        "preceding_empty_pct": round(float(pre_empty), 2),
        "succeeding_empty_pct": round(float(suc_empty), 2),
        "both_empty_pct": round(float(both_empty), 2),
        "preceding_median_lines": int(pre_lines.median()),
        "succeeding_median_lines": int(suc_lines.median()),
        "preceding_mean_lines": round(float(pre_lines.mean()), 2),
        "succeeding_mean_lines": round(float(suc_lines.mean()), 2),
    }
    print(f"  preceding_code  empty: {pre_empty:6.2f}%   median {pre_lines.median():.0f} lines   mean {pre_lines.mean():.1f}")
    print(f"  succeeding_code empty: {suc_empty:6.2f}%   median {suc_lines.median():.0f} lines   mean {suc_lines.mean():.1f}")
    print(f"  both empty:            {both_empty:6.2f}%")
    if abs(pre_empty - suc_empty) > 5:
        print("  ** MATERIAL ASYMMETRY IN AVAILABILITY -- a C2p-vs-C2s gap would be")
        print("     partly an input-availability artifact, not a directional effect. **")
    print()

    # --- 6. CONTAINMENT: does the context leak the comment itself? -------
    # Spotted in row 4 of the raw file: preceding_code held the whole enclosing
    # function, comment included. If that is systematic it is leakage, and for the
    # directional probe it is fatal -- C2p would carry the comment twice.
    print("--- containment: is commenttext inside its own context fields? ---")
    contain = {}
    sample = df.sample(n=min(5000, len(df)), random_state=13)
    for c in CODE_FIELDS:
        hits = 0
        considered = 0
        for ct, code in zip(sample["commenttext"], sample[c]):
            nc, ncode = normalise_comment(ct), normalise_comment(code)
            if not nc or not ncode:
                continue
            considered += 1
            if nc in ncode:
                hits += 1
        pct = hits / considered * 100 if considered else 0.0
        contain[c] = {
            "sampled": int(considered),
            "contains_comment": int(hits),
            "pct": round(pct, 2),
        }
        print(f"  {c:<18} {hits:>6,}/{considered:<6,} = {pct:5.2f}% contain the comment")
    stats["containment"] = contain
    if max(v["pct"] for v in contain.values()) > 5:
        print("  ** LEAKAGE: the comment appears inside its own code context. **")
        print("     Context conditions must strip it, or C1-C4 feed the comment twice")
        print("     and the directional probe is confounded.")
    print()

    # --- 7. duplicate preview (full analysis in DEDUP_REPORT.md) ---------
    exact = int(len(df) - df["commenttext"].nunique())
    norm = df["commenttext"].map(normalise_comment)
    near = int(len(df) - norm.nunique())
    stats["duplicates_preview"] = {
        "exact_dup_rows": exact,
        "exact_dup_pct": round(exact / len(df) * 100, 2),
        "normalised_dup_rows": near,
        "normalised_dup_pct": round(near / len(df) * 100, 2),
    }
    print("--- duplicate preview (full analysis -> DEDUP_REPORT.md) ---")
    print(f"  exact duplicate rows:      {exact:>7,}  ({exact / len(df) * 100:5.2f}%)")
    print(f"  normalised duplicate rows: {near:>7,}  ({near / len(df) * 100:5.2f}%)")
    if exact / len(df) * 100 > 5:
        print("  ** >5% -- splits MUST be dedup-aware (risk R1). **")
    print()

    OUT.write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
