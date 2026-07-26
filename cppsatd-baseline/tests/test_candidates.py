import re
from pathlib import Path

import pytest

from src import candidates

ROOT = Path(__file__).resolve().parent.parent
MANUAL_CSV = ROOT / "data" / "raw" / "manual_annotations.csv"

needs_dataset = pytest.mark.skipif(
    not MANUAL_CSV.exists(), reason="manual_annotations.csv is gitignored raw data"
)


def test_pattern_files_hold_the_published_counts():
    assert len(candidates.load_etf_patterns()) == candidates.N_ETF_PATTERNS == 21
    assert len(candidates.load_htf_keywords()) == candidates.N_HTF_PATTERNS == 656


def test_htf_keyword_reader_chops_the_trailing_comma():
    kws = candidates.load_htf_keywords()
    assert "should this" in kws
    assert not any(k.endswith(",") for k in kws)
    # Quirk 1: the last line has no comma, so the chop eats a real character.
    assert kws[-1] == "\\?"


def test_two_htf_patterns_do_not_compile_and_are_reported_not_swallowed():
    compiled, dropped = candidates.compile_htf()
    assert len(compiled) == 654
    assert dropped == ["the hell[", "is hell["]


def test_etf_folds_case_and_matches_substrings():
    assert candidates.is_etf("// TODO: later")
    assert candidates.is_etf("// todo: later")
    assert candidates.is_etf("/* FiXmE */")
    assert candidates.is_etf("// this is a HACK")
    assert not candidates.is_etf("// increments the counter")


def test_etf_regex_patterns_are_live_not_literal():
    # `.*?work.*?around.*?` is a regex in the reference, not an escaped literal.
    assert candidates.is_etf("// a work-around for the mutex")
    assert candidates.is_etf("// temporary fix until upstream lands")


def test_htf_is_case_sensitive_unlike_etf():
    compiled, _ = candidates.compile_htf()
    # No question mark in either string -- see the bare-`?` test below for why.
    assert candidates.is_htf("// should this be here.", compiled)
    assert not candidates.is_htf("// SHOULD THIS BE HERE.", compiled)


def test_bare_question_mark_makes_any_questioning_comment_a_candidate():
    """The chop in quirk 1 turns `\\?$` into `\\?`, dropping the end-anchor.

    Consequence: any comment containing a question mark anywhere is an HTF candidate.
    That is 1,319 rows, 24.9% of all HTF matches (COUNTS.md §3). It is the single
    largest driver of the candidate set after `todo`, and it is why the keyword
    ceiling's precision is only 0.68 -- worth a sentence in the paper, because it makes
    the ceiling argument concrete rather than abstract.
    """
    compiled, _ = candidates.compile_htf()
    assert candidates.is_htf("// does the caller own this pointer?", compiled)
    assert not candidates.is_htf("// the caller owns this pointer.", compiled)


def test_htf_patterns_are_compiled_as_regexes_not_escaped_literals():
    """The one deliberate departure from the published notebook (see module docstring)."""
    compiled, _ = candidates.compile_htf(["not [\\w\\s]*good"])
    assert candidates.is_htf("// this is not very good", compiled)
    # Under the published `re.escape` reading, only the literal would match.
    assert not re.search(re.escape("not [\\w\\s]*good"), "// this is not very good")


def test_htf_only_fires_where_etf_did_not():
    flags = candidates.candidate_flags(["// TODO: should this be here?"])
    assert flags.loc[0, "etf"]
    assert not flags.loc[0, "htf"]  # ETF already claimed it
    assert flags.loc[0, "candidate"]


def test_non_string_input_is_treated_as_empty():
    flags = candidates.candidate_flags([None, 3, ""])
    assert not flags["candidate"].any()


@needs_dataset
def test_reproduces_the_published_satd_partition():
    """The load-bearing claim: TP 13,044 and FN 25, exactly.

    These are the two quantities the descriptor publishes to the unit, and they are what
    the §3.1 ceiling argument rests on. If this test ever fails, Table 1 is wrong and the
    T1b split has to be rebuilt -- do not adjust the numbers to match.
    """
    import pandas as pd

    from src.data import load_manual

    df = load_manual(MANUAL_CSV).reset_index(drop=True)
    df = pd.concat([df, candidates.candidate_flags(df["commenttext"].values)], axis=1)
    satd = df["manual_annotation"] != "NON-SATD"

    assert int((satd & df["candidate"]).sum()) == 13044
    assert int((satd & ~df["candidate"]).sum()) == 25

    fn_classes = df.loc[satd & ~df["candidate"], "manual_annotation"].value_counts()
    assert fn_classes.to_dict() == {"DESIGN/CODE": 17, "REQUIREMENT": 4, "DEFECT": 4}


@needs_dataset
def test_non_satd_side_disagrees_by_exactly_the_documented_amount():
    """231 rows, all NON-SATD. Documented in COUNTS.md §3; not a silent tolerance."""
    from src.data import load_manual

    df = load_manual(MANUAL_CSV).reset_index(drop=True)
    flags = candidates.candidate_flags(df["commenttext"].values)
    assert int(flags["candidate"].sum()) == 19204 == 18973 + 231
    assert int(flags["etf"].sum()) == 13901
    assert int(flags["htf"].sum()) == 5303
