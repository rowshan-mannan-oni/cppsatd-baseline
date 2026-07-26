"""Re-derivation of the ETF/HTF candidate flag. Owner: Rowshan. Week 0.

`manual_annotations.csv` ships no candidate flag (COUNTS.md §3), so the 18,973 / 16,125
partition that defines task T1b has to be reconstructed by running the authors' own
patterns. That makes this module a dependency of `splits.py`, not just of B0, and
reproducing 18,973 is itself a validation result for the paper.

Everything here is a port of the two notebooks shipped in
`data/raw/cppsatd.data.extraction/`, with one deliberate departure that is documented
below and in COUNTS.md §3, because the notebooks as published do not reproduce the
published counts and this version does.

Quirks kept, because they change which comments match:

  1. `get_htf_keywords` reads each line as `line.strip()[:-1]`, chopping the trailing
     comma. The last line of `hard_to_find_features.txt` has no trailing comma, so the
     chop eats a real character: `\\?$` becomes `\\?`. Kept.
  2. ETF folds case (`c.lower()`); HTF does not. `Should this` is not an HTF match. Kept.
  3. HTF is evaluated only on comments ETF did not already match
     (htf_extraction_pipeline cell 5), so `etf` and `htf` are disjoint by construction
     and candidates = etf | htf. Kept.

THE ONE DEPARTURE. `check_htf_satd` (cell 9) reads
`re.search(re.escape(keyword), comment)`. That `re.escape` makes every metacharacter in
the pattern file literal, so `not [\\w\\s]*good` would match only the 15-character string
`not [\\w\\s]*good` -- and roughly a third of the 656 HTF patterns are written as regexes,
so they would be dead on arrival. We drop the escape and compile the patterns as the
regexes they plainly are. Measured on `manual_annotations.csv`, against the published
counts (grid in COUNTS.md §3):

    escaped, as published : TP 12,749  FN 320   -- misses 295 of the 13,044
    unescaped regex       : TP 13,044  FN  25   -- EXACT on both

The escaped reading is off by 295 on a quantity the descriptor publishes to the unit; the
unescaped reading hits it dead on, and hits the 25 non-candidate SATD dead on too. The
notebook is a cleaned-up rewrite of what was actually run. Two of the 656 patterns do not
compile as regexes and are dropped, which is noted in the report rather than papered over.

Do not "improve" the matcher beyond this. The candidate set is the population the dataset
was built from; a better matcher produces a different T1b and a different Table 1, and the
§3.1 ceiling argument stops being about the dataset in front of us.

Residual disagreement is 231 rows, all on the NON-SATD side (FP 6,160 vs a published
5,929). Those are comments the authors' sampler placed in the non-candidate pool that our
patterns flag -- the authors matched text extracted from srcML XML, which differs from the
CSV's `commenttext` in ways the replication package does not let us reconstruct. Agreement
on the SATD side is exact; disagreement on the sampled non-candidates is 1.43%.
"""

import re
from pathlib import Path

import pandas as pd

# data/raw/cppsatd.data.extraction/, relative to the repo root.
EXTRACTION_DIR = Path(__file__).resolve().parent.parent / "data" / "raw" / "cppsatd.data.extraction"
ETF_PATTERN_FILE = EXTRACTION_DIR / "easy_to_find_features.txt"
HTF_PATTERN_FILE = EXTRACTION_DIR / "hard_to_find_features.txt"

N_ETF_PATTERNS = 21
N_HTF_PATTERNS = 656

# The 14 substrings ETF tests with `in`, in file order.
_ETF_SUBSTRINGS = (
    "todo", "fixme", "to-do", "to do", "fix me", "optimize:", "future:",
    "revisit", "xx", "kludge", "hack", "refactor", "bug:", "issue:",
)

# The 7 it tests with `re.search`, in file order. Genuine regexes here -- unlike HTF,
# ETF does not escape them.
_ETF_REGEXES = tuple(
    re.compile(p) for p in (
        r".*? temp.*? fix.*?",
        r"temp.*? fix.*?",
        r".*?work.*?around.*?",
        r".*? temp.*? patch.*?",
        r"temp.*? patch.*?",
        r".*? temp.*? sol.*?",
        r"temp.*? sol.*?",
    )
)


def load_etf_patterns(path=ETF_PATTERN_FILE):
    """Read the ETF pattern file the way `get_htf_keywords` reads the HTF one.

    Only used to assert the count; `is_etf` hard-codes the same 21 patterns because the
    reference `check_etf_satd` hard-codes them too, and its 14/7 substring/regex split
    is not recoverable from the file.
    """
    with open(path, encoding="utf-8") as fh:
        return [line.strip()[:-1] for line in fh]


def load_htf_keywords(path=HTF_PATTERN_FILE):
    """Port of `get_htf_keywords` (htf_extraction_pipeline cell 8), quirk 1 included."""
    with open(path, encoding="utf-8") as fh:
        return [line.strip()[:-1] for line in fh]


def compile_htf(keywords=None):
    """Compile the HTF keywords as regexes. See "THE ONE DEPARTURE" above.

    Returns (compiled, dropped). `dropped` holds the patterns that are not valid regex
    syntax; there are 2 of them and they are reported, not silently swallowed.
    """
    if keywords is None:
        keywords = load_htf_keywords()
    compiled, dropped = [], []
    for k in keywords:
        try:
            compiled.append(re.compile(k))
        except re.error:
            dropped.append(k)
    return compiled, dropped


def is_etf(comment):
    """Port of `check_etf_satd` (etf_extraction_pipeline cell 35). Case-folded."""
    c = comment.lower()
    if any(s in c for s in _ETF_SUBSTRINGS):
        return True
    return any(rx.search(c) for rx in _ETF_REGEXES)


def is_htf(comment, compiled):
    """Port of `check_htf_satd` (cell 9), unescaped. No case folding."""
    return any(rx.search(comment) for rx in compiled)


def candidate_flags(comments, htf_keywords=None):
    """Flag each comment as etf / htf / candidate.

    Returns a DataFrame with three boolean columns aligned to `comments`. `htf` is only
    ever True where `etf` is False, matching the pipeline's two-stage structure.
    """
    compiled, _dropped = compile_htf(htf_keywords)

    etf, htf = [], []
    for comment in comments:
        text = comment if isinstance(comment, str) else ""
        e = is_etf(text)
        etf.append(e)
        htf.append(False if e else is_htf(text, compiled))

    out = pd.DataFrame({"etf": etf, "htf": htf})
    out["candidate"] = out["etf"] | out["htf"]
    return out
