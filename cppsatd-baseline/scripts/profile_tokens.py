"""Token-length distributions and truncation rates. Fills SCHEMA.md §8.

Owner: Rowshan. Week 0, item 6. Mainul asked for this by Fri 31 Jul -- it decides how
much of C4 survives CodeBERT's 512-token limit, which is the input to his C3/C4 decision.

    python scripts/profile_tokens.py            # -> data/TOKEN_STATS.json

Tokenizer is `microsoft/codebert-base` (RoBERTa BPE, 50,265 vocab, model_max_length 512),
the tokenizer M2 actually trains with. CodeT5 uses a different one; if the paper ever
reports a CodeT5-specific truncation rate it has to be recomputed, not reused.

⚠️ The per-condition windows below are a PROFILING ESTIMATE, not the production
assembler. `src/context.py` (Mainul, W0 item 3) owns the real one, with symmetric token
budgeting and per-example budget logging. This script slices whole lines and truncates
naively on the right, which is the pessimistic case -- it answers "how often does the
naive assembly overflow 512", which is exactly the question §8 asks. Once context.py
lands, the truncation table should be regenerated through it and the two compared.
"""

import json
import sys
from pathlib import Path

import numpy as np
from transformers import AutoTokenizer

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.data import load_manual, normalise_comment  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MANUAL_CSV = ROOT / "data" / "raw" / "manual_annotations.csv"
OUT_JSON = ROOT / "data" / "TOKEN_STATS.json"

TOKENIZER = "microsoft/codebert-base"
MAX_LENGTH = 512

# (name, preceding lines kept, succeeding lines kept). None means "all".
CONDITIONS = (
    ("C0", 0, 0),
    ("C1", 1, 1),
    ("C2", 4, 4),
    ("C3", 16, 16),
    ("C4", None, None),
    ("C2p", 4, 0),
    ("C2s", 0, 4),
)

PERCENTILES = (50, 75, 90, 95, 99)


def strip_own_comment(code, comment):
    """Drop lines of `code` that reproduce the comment (SCHEMA.md §6).

    35.92% of preceding_code contains its own commenttext, so leaving it in feeds the
    model the comment twice and inflates every token count. Matching is on the
    normalised form -- whitespace and marker differences defeat str.replace.
    """
    if not code or not comment:
        return code
    wanted = {normalise_comment(line) for line in comment.split("\n")}
    wanted.discard("")
    if not wanted:
        return code
    return "\n".join(
        line for line in code.split("\n") if normalise_comment(line) not in wanted
    )


def window(text, n_lines, from_end):
    """Keep n_lines from the end (preceding) or the start (succeeding)."""
    if n_lines == 0:
        return ""
    lines = text.split("\n") if text else []
    if n_lines is None:
        return text
    return "\n".join(lines[-n_lines:] if from_end else lines[:n_lines])


def build(row, n_pre, n_suc):
    """CASTI's `comment [SEP] code` shape, with the code fields in source order."""
    comment = row["commenttext"]
    pre = window(strip_own_comment(row["preceding_code"], comment), n_pre, from_end=True)
    suc = window(strip_own_comment(row["succeeding_code"], comment), n_suc, from_end=False)
    code = "\n".join(p for p in (pre, suc) if p)
    return comment if not code else f"{comment} </s> {code}"


def describe(lengths):
    a = np.asarray(lengths, dtype=float)
    out = {"mean": round(float(a.mean()), 1), "max": int(a.max())}
    for p in PERCENTILES:
        out[f"p{p}"] = int(np.percentile(a, p))
    return out


def token_lengths(tok, texts):
    """Raw BPE length, no specials, no truncation."""
    out = []
    batch = 2000
    for i in range(0, len(texts), batch):
        enc = tok(list(texts[i : i + batch]), add_special_tokens=False)["input_ids"]
        out.extend(len(x) for x in enc)
    return out


def main():
    tok = AutoTokenizer.from_pretrained(TOKENIZER)
    df = load_manual(MANUAL_CSV)
    stats = {
        "tokenizer": TOKENIZER,
        "max_length": MAX_LENGTH,
        "n_rows": int(len(df)),
        "fields": {},
        "conditions": {},
    }

    for field in ("commenttext", "preceding_code", "succeeding_code"):
        lens = token_lengths(tok, df[field].values)
        stats["fields"][field] = describe(lens)
        print(f"{field:16s} {stats['fields'][field]}")

    records = df.to_dict("records")
    for name, n_pre, n_suc in CONDITIONS:
        texts = [build(r, n_pre, n_suc) for r in records]
        # +2 for <s> and </s>, which count against the 512 budget.
        lens = [n + 2 for n in token_lengths(tok, texts)]
        n_trunc = sum(1 for n in lens if n > MAX_LENGTH)
        stats["conditions"][name] = {
            **describe(lens),
            "n_truncated": n_trunc,
            "pct_truncated": round(100.0 * n_trunc / len(lens), 2),
        }
        print(f"{name:16s} {stats['conditions'][name]}")

    OUT_JSON.write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(f"\nwrote {OUT_JSON}")


if __name__ == "__main__":
    main()
