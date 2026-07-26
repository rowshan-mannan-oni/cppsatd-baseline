"""Dataset loading, cleaning, and label handling.

Owner: Rowshan (schema, cleaning) / Hamim (loading + label mapping). Week 0.

Contract this module must satisfy before G0:
  - load_manual(path)          -> DataFrame of the 35,098 manually annotated rows
  - load_all_comments(path)    -> DataFrame of the 531,367 mined comments
  - normalise_comment(text)    -> lowercased, whitespace-collapsed, comment markers
                                  stripped; used by the dedup analysis AND by
                                  splits.py, so both must call the same function
  - assemble(row, context)     -> see below; implemented in src/context.py by Mainul

CONTEXT ASSEMBLY LIVES IN src/context.py, NOT HERE (open decision #2, settled).
Mainul's W0 item 3 owns the seven context conditions, the CASTI `comment [SEP] code`
format, symmetric token budgeting, and per-example budget logging -- all of which back
his contribution C3. Building it here too would duplicate work on his critical path
(§8: "must not be built twice"). `assemble` below is the interface train.py calls; it
delegates to src.context and fails loudly until that module exists.

Row key is (projectname, comment_id), NEVER comment_id alone -- ids restart per project
and 2,144 of them repeat across projects (SCHEMA.md §2).
"""

import re

import pandas as pd

CONTEXT_CONDITIONS = ("C0", "C1", "C2", "C3", "C4", "C2p", "C2s")

# Label literals exactly as they appear in manual_annotations.csv (SCHEMA.md §4).
# Uppercase, and DESIGN/CODE carries a forward slash.
NON_SATD_LABEL = "NON-SATD"
SATD_CLASSES = ("DESIGN/CODE", "REQUIREMENT", "DEFECT", "TEST", "DOCUMENTATION")
ALL_LABELS = (NON_SATD_LABEL,) + SATD_CLASSES

# DESIGN/CODE needs a slash-free form for filenames, run ids, and LaTeX (SCHEMA.md §4).
LABEL_SLUGS = {
    "NON-SATD": "non_satd",
    "DESIGN/CODE": "design_code",
    "REQUIREMENT": "requirement",
    "DEFECT": "defect",
    "TEST": "test",
    "DOCUMENTATION": "documentation",
}

# projectname literals -- lowercase, react-native hyphenated (SCHEMA.md §3).
PROJECTS = ("bitcoin", "godot", "react-native", "swift", "tensorflow")

ROW_KEY = ("projectname", "comment_id")

EXPECTED_COLUMNS = (
    "comment_id",
    "commenttext",
    "preceding_code",
    "succeeding_code",
    "file_id",
    "projectname",
    "manual_annotation",
)


def _read_csv(path):
    """Read as strings with no NaN coercion -- 'missing' is always the empty string."""
    return pd.read_csv(path, dtype=str, keep_default_na=False, na_values=[])


def load_manual(path):
    """Load manual_annotations.csv and validate it against SCHEMA.md."""
    df = _read_csv(path)

    missing = set(EXPECTED_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"{path}: missing expected columns {sorted(missing)}")

    unknown_labels = set(df["manual_annotation"]) - set(ALL_LABELS)
    if unknown_labels:
        raise ValueError(f"{path}: unexpected manual_annotation values {sorted(unknown_labels)}")

    if df.duplicated(subset=list(ROW_KEY)).any():
        n = int(df.duplicated(subset=list(ROW_KEY)).sum())
        raise ValueError(
            f"{path}: {n} rows share a (projectname, comment_id) key; that key must be unique"
        )

    return df


def load_all_comments(path):
    """Load cppsatd.csv, the 531,367 mined comments. No label column."""
    return _read_csv(path)


def normalise_comment(text):
    """Lowercase, strip comment markers, collapse whitespace.

    The dedup analysis, splits.py, and context assembly must all call this one
    function, or the dedup boundary and the split boundary drift apart.
    Moved here from scripts/profile_schema.py per SCHEMA.md §6; that script now
    imports this function so there is exactly one implementation.

    Handles Doxygen markers (`//!`, `/*!`, `//!<`, `///<`) as well as plain `//` and
    `/* */`. The original in profile_schema.py claimed to strip `//!` but its
    character class was `[*/]+`, so it left a bare `!` behind: `//! TODO` normalised
    to `! todo` rather than `todo`. That split otherwise-identical comments into
    different dedup groups, which is a leakage path (risk R1) on Godot and Bitcoin,
    both heavy Doxygen users. A `!` inside the comment body is preserved.
    """
    if not isinstance(text, str):
        return ""
    t = text.replace("\r\n", "\n")
    t = re.sub(r"/\*+!?<?|\*+/", " ", t)              # /* */ /** */ /*! */ /**< */
    t = re.sub(r"^\s*[*/]+!?<?", " ", t, flags=re.M)  # leading // /// //! //!< ///< *
    t = re.sub(r"\s+", " ", t)
    return t.strip().lower()


def binary_label(annotation):
    """T1/T1b target: 1 if the comment is SATD of any type, else 0."""
    return int(annotation != NON_SATD_LABEL)


def five_class_label(annotation):
    """T2 target. Raises on NON-SATD -- T2 runs on the 13,044 SATD rows only."""
    if annotation == NON_SATD_LABEL:
        raise ValueError("NON-SATD has no five-class label; T2 excludes it")
    if annotation not in SATD_CLASSES:
        raise ValueError(f"unknown annotation {annotation!r}")
    return annotation


def label_slug(annotation):
    """Filename/run-id/LaTeX-safe form. 'DESIGN/CODE' -> 'design_code'."""
    try:
        return LABEL_SLUGS[annotation]
    except KeyError:
        raise ValueError(f"unknown annotation {annotation!r}") from None


def assemble(row, context, **kwargs):
    """Build the model input string for one context condition.

    Implemented in src/context.py (Mainul, W0 item 3) -- see the module docstring.
    This wrapper exists so train.py has a stable import site regardless of where the
    implementation lands.

    Expected contract:
        assemble(row: Mapping, context: str, *, tokenizer=None, max_length=512) -> str

    `row` is one record with at least `commenttext`, `preceding_code`, and
    `succeeding_code`. `context` is one of CONTEXT_CONDITIONS. The implementation must
    strip the comment out of the code fields before assembling (35.92% of
    preceding_code contains its own commenttext -- SCHEMA.md §6) and must budget tokens
    symmetrically rather than relying on naive right-truncation.
    """
    if context not in CONTEXT_CONDITIONS:
        raise ValueError(f"unknown context condition {context!r}; expected one of {CONTEXT_CONDITIONS}")

    try:
        from src.context import assemble as _assemble
    except ImportError as exc:
        raise NotImplementedError(
            "context assembly lives in src/context.py (Mainul, W0 item 3) and is not "
            "implemented yet; C0 is the only condition train.py can run without it"
        ) from exc

    return _assemble(row, context, **kwargs)


def model_input(row, context, **kwargs):
    """assemble(), but C0 (comment only) short-circuits and needs no context.py.

    Lets the harness run end-to-end at C0 before Mainul's module lands.
    """
    if context == "C0":
        return row["commenttext"]
    return assemble(row, context, **kwargs)
