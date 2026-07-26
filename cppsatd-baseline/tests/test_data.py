import pandas as pd
import pytest

from src import data

# Synthetic rows shaped like manual_annotations.csv (SCHEMA.md §1). No real CppSATD data.
SYNTHETIC_ROWS = [
    {
        "comment_id": "0",
        "commenttext": "// TODO: fix this later",
        "preceding_code": "int f() {\n  // TODO: fix this later\n  return 1;\n}",
        "succeeding_code": "int g() { return 2; }",
        "file_id": "10.cpp",
        "projectname": "tensorflow",
        "manual_annotation": "DESIGN/CODE",
    },
    {
        "comment_id": "0",  # same id, different project -- legal, see SCHEMA.md §2
        "commenttext": "// increments the counter",
        "preceding_code": "",
        "succeeding_code": "++counter;",
        "file_id": "11.h",
        "projectname": "bitcoin",
        "manual_annotation": "NON-SATD",
    },
    {
        "comment_id": "1",
        "commenttext": "/* HACK: works around a mutex_ bug */",
        "preceding_code": "lock();",
        "succeeding_code": "unlock();",
        "file_id": "12.cpp",
        "projectname": "tensorflow",
        "manual_annotation": "DOCUMENTATION",
    },
]


def _write_csv(tmp_path, rows, name="manual.csv"):
    path = tmp_path / name
    pd.DataFrame(rows).to_csv(path, index=False)
    return path


def test_load_manual_reads_all_fields_as_strings(tmp_path):
    df = data.load_manual(_write_csv(tmp_path, SYNTHETIC_ROWS))

    assert len(df) == 3
    assert list(df.columns) == list(SYNTHETIC_ROWS[0])
    assert df["comment_id"].dtype == object
    # empty preceding_code stays "" and does not become NaN
    assert df.loc[1, "preceding_code"] == ""


def test_load_manual_allows_comment_id_repeated_across_projects(tmp_path):
    # comment_id 0 appears in both tensorflow and bitcoin -- must NOT be rejected
    df = data.load_manual(_write_csv(tmp_path, SYNTHETIC_ROWS))
    assert (df["comment_id"] == "0").sum() == 2


def test_load_manual_rejects_duplicate_row_key(tmp_path):
    rows = SYNTHETIC_ROWS + [dict(SYNTHETIC_ROWS[0])]  # duplicate (tensorflow, 0)
    with pytest.raises(ValueError, match="projectname, comment_id"):
        data.load_manual(_write_csv(tmp_path, rows))


def test_load_manual_rejects_unknown_label(tmp_path):
    rows = [dict(SYNTHETIC_ROWS[0], manual_annotation="MAYBE-SATD")]
    with pytest.raises(ValueError, match="MAYBE-SATD"):
        data.load_manual(_write_csv(tmp_path, rows))


def test_load_manual_rejects_missing_column(tmp_path):
    rows = [{k: v for k, v in SYNTHETIC_ROWS[0].items() if k != "succeeding_code"}]
    with pytest.raises(ValueError, match="succeeding_code"):
        data.load_manual(_write_csv(tmp_path, rows))


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("// TODO: fix this", "todo: fix this"),
        ("///  TODO: fix this  ", "todo: fix this"),
        ("/* TODO: fix this */", "todo: fix this"),
        ("/** TODO: fix this */", "todo: fix this"),
        ("// TODO:\r\n// fix this", "todo: fix this"),
        ("  //   TODO:   fix    this  ", "todo: fix this"),
    ],
)
def test_normalise_comment_collapses_marker_and_whitespace_variants(raw, expected):
    assert data.normalise_comment(raw) == expected


@pytest.mark.parametrize(
    "raw",
    [
        "//! TODO: fix this",
        "/*! TODO: fix this */",
        "//!< TODO: fix this",
        "///< TODO: fix this",
        "/**< TODO: fix this */",
    ],
)
def test_normalise_comment_strips_doxygen_markers(raw):
    """Regression: the original left a bare '!' behind, splitting dedup groups (R1).

    Godot and Bitcoin both use Doxygen heavily, so `//!` vs `//` on otherwise
    identical comments must not produce different normalised forms.
    """
    assert data.normalise_comment(raw) == "todo: fix this"


def test_normalise_comment_preserves_bang_inside_the_body():
    """Only leading markers are stripped; punctuation in the text survives."""
    assert data.normalise_comment("// this is wrong!") == "this is wrong!"
    assert data.normalise_comment("// a != b") == "a != b"


def test_doxygen_and_plain_markers_normalise_together():
    """The actual dedup consequence: these three must land in one group."""
    forms = ["// TODO: fix this", "//! TODO: fix this", "/*! TODO: fix this */"]
    assert len({data.normalise_comment(f) for f in forms}) == 1


def test_normalise_comment_handles_non_strings_and_empty():
    assert data.normalise_comment("") == ""
    assert data.normalise_comment(None) == ""
    assert data.normalise_comment(float("nan")) == ""


def test_normalise_comment_matches_profile_schema_reference():
    """SCHEMA.md §6 requires dedup, splits, and context assembly to share one function."""
    from scripts.profile_schema import normalise_comment as reference

    for row in SYNTHETIC_ROWS:
        assert data.normalise_comment(row["commenttext"]) == reference(row["commenttext"])


def test_normalise_comment_detects_containment_case_from_schema():
    """The §6 leak: preceding_code holds the whole block, comment included."""
    row = SYNTHETIC_ROWS[0]
    assert data.normalise_comment(row["commenttext"]) in data.normalise_comment(row["preceding_code"])


def test_binary_label():
    assert data.binary_label("NON-SATD") == 0
    assert data.binary_label("DESIGN/CODE") == 1
    assert data.binary_label("DOCUMENTATION") == 1


def test_five_class_label_rejects_non_satd():
    assert data.five_class_label("DEFECT") == "DEFECT"
    with pytest.raises(ValueError, match="NON-SATD"):
        data.five_class_label("NON-SATD")


def test_label_slug_makes_design_code_filename_safe():
    assert data.label_slug("DESIGN/CODE") == "design_code"
    assert "/" not in data.label_slug("DESIGN/CODE")
    with pytest.raises(ValueError):
        data.label_slug("NOPE")


def test_model_input_c0_needs_no_context_module():
    row = SYNTHETIC_ROWS[0]
    assert data.model_input(row, "C0") == row["commenttext"]


def test_assemble_rejects_unknown_condition():
    with pytest.raises(ValueError, match="unknown context condition"):
        data.assemble(SYNTHETIC_ROWS[0], "C99")


def test_assemble_fails_loudly_until_context_module_exists():
    """Guards the open-decision-#2 seam: C1-C4/C2p/C2s belong to src/context.py."""
    pytest.importorskip  # noqa: B018 - readability; the real check is below
    try:
        import src.context  # noqa: F401
    except ImportError:
        with pytest.raises(NotImplementedError, match="src/context.py"):
            data.assemble(SYNTHETIC_ROWS[0], "C2")
    else:
        pytest.skip("src/context.py now exists; Mainul's implementation supersedes this guard")
