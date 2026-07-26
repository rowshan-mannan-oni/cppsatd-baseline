# CppSATD Schema

**Owner:** Rowshan · **Verified:** Sun 26 Jul 2026 · **Source:** `manual_annotations.csv`, 35,098 rows
**Reproduce:** `python scripts/profile_schema.py` · `python scripts/profile_tokens.py`
**Status:** ✅ complete — §8 token distributions filled 26 Jul.

Hamim and Mainul both build against this file. Three things below change how you build:
**§2 (the row key is not `comment_id`)**, **§5 (`preceding_code` is empty 48% of the
time)**, and **§6 (the comment leaks into its own context)**.

There is also a **candidate flag the dataset does not ship**. It is re-derived into
`data/candidates.csv` by `scripts/derive_candidates.py` and is the only source of truth
for T1b membership — see [COUNTS.md §3](COUNTS.md).

---

## 1. Fields

Seven columns, all read as strings. No NaNs and no whitespace-only cells anywhere —
"missing" is always the empty string.

| # | Field | Type | Empty | Unique | Notes |
|---|---|---|---|---|---|
| 1 | `comment_id` | int-as-str | 0.00% | 32,954 | ⚠️ **not unique** — see §2 |
| 2 | `commenttext` | str | 0.00% | 30,598 | the comment, markers included |
| 3 | `preceding_code` | str | **48.07%** | 16,442 | ⚠️ see §5, §6 |
| 4 | `succeeding_code` | str | 9.21% | 29,133 | |
| 5 | `file_id` | str | 0.00% | 9,341 | e.g. `1023.h`, `835.cpp`; unique only within a project (10,342 project-file pairs) |
| 6 | `projectname` | categorical | 0.00% | 5 | see §3 |
| 7 | `manual_annotation` | categorical | 0.00% | 6 | see §4 |

---

## 2. ⚠️ The row key is `(projectname, comment_id)`, not `comment_id`

`comment_id` repeats **2,144 times** across the file — ids restart per project, so
`comment_id = 0` exists in both `react-native` and `tensorflow`.

| Key | Distinct |
|---|---|
| `comment_id` | 32,954 ❌ |
| `(projectname, comment_id)` | **35,098** ✅ |
| `(projectname, file_id, comment_id)` | 35,098 ✅ (redundant) |

**Consequence for `splits.py`:** split JSONs must key on `(projectname, comment_id)` or on
the zero-based CSV row index — **never on `comment_id` alone**. Doing so would silently
merge 2,144 pairs of unrelated comments across projects and corrupt every split, LOPO most
of all. Recommend the row index for compactness, with `(projectname, comment_id)` carried
alongside for human readability.

**Consequence for Hamim's W1 assertions:** the "no row id appears in two splits" check must
use the composite key.

---

## 3. `projectname` — literal values

Lowercase, and React Native is **hyphenated**:

```
bitcoin   godot   react-native   swift   tensorflow
```

Use these exact strings in `lopo_{project}.json`. Distribution is heavily uneven —
`tensorflow` (41.8%) and `swift` (28.1%) are 70% of the corpus, `bitcoin` is 3.8%. Full
per-project class counts and the LOPO feasibility warning are in
[COUNTS.md](COUNTS.md#5-per-project-breakdown).

---

## 4. `manual_annotation` — literal values

Uppercase, and Design/Code contains a **forward slash**:

| Literal | Count | % | Binary |
|---|---|---|---|
| `NON-SATD` | 22,029 | 62.76% | negative |
| `DESIGN/CODE` | 8,242 | 23.48% | positive |
| `REQUIREMENT` | 3,917 | 11.16% | positive |
| `DEFECT` | 442 | 1.26% | positive |
| `TEST` | 422 | 1.20% | positive |
| `DOCUMENTATION` | 46 | 0.13% | positive |

- **Binary label:** `manual_annotation != "NON-SATD"` → 13,069 positive / 22,029 negative.
- **Five-class label:** the five non-`NON-SATD` values.
- **Skew:** 8,242 : 46 = **179.2 : 1**.
- `DESIGN/CODE` needs escaping or slug-mapping in filenames, run ids, and LaTeX
  (`Design\slash Code`). Pick one slug now — suggest `design_code` — and use it everywhere.

---

## 5. ⚠️ Size distributions, and the availability asymmetry

Lines per field:

| Field | mean | p50 | p75 | p90 | p95 | p99 | max | **empty** |
|---|---|---|---|---|---|---|---|---|
| `commenttext` | 3.7 | 1 | 3 | 7 | 11 | 33 | 725 | 0.0% |
| `preceding_code` | 4.7 | 1 | 5 | 12 | 18 | 43 | 418 | **48.07%** |
| `succeeding_code` | 5.3 | 4 | 6 | 11 | 15 | 29 | 452 | 9.21% |

**This is the number Mainul asked for, and it is a problem for contribution C3.**

| | `preceding_code` | `succeeding_code` |
|---|---|---|
| empty | **48.07%** | **9.21%** |
| median lines | 1 | 4 |
| mean lines | 4.7 | 5.3 |
| both empty | 3.87% | |

A **39-point gap in availability**. C2p (preceding only) has no input at all for nearly
half the dataset, while C2s (succeeding only) has input for 91% of it. **Any raw C2p-vs-C2s
gap therefore measures input availability at least as much as directional information**,
which is exactly the artifact Mainul's risk list names as the biggest threat to his
headline finding.

**What this forces on RQ3** — decide before W3, not after:

1. Report the directional probe on the **3.87%-excluded subset where both directions are
   non-empty** (≈ 51% of rows), so C2p and C2s are compared on equal footing. This is the
   honest primary number.
2. Report the full-set version alongside, with the availability gap stated.
3. The **asymmetry itself is a finding** worth reporting: SATD comments in C++ are roughly
   5× more likely to have code after them than before, which is consistent with comments
   annotating what follows. That is a fact about the corpus, independent of any model.

Also relevant to C3/C4: `preceding_code` p99 is 43 lines and `succeeding_code` p99 is 29,
so **condition C3 (±16 lines) already captures ≥ p90 of both fields**. C3 and C4 will be
nearly identical for most rows, which is precisely the collapse Mainul's risk list
anticipated. Consider dropping one, or defining C4 as "full, and here is how often that
exceeds C3" with the number stated.

---

## 6. ⚠️ Containment — the comment leaks into its own context

Sampled 5,000 rows, normalised (lowercased, comment markers stripped, whitespace collapsed):

| Field | Contains its own `commenttext` |
|---|---|
| `preceding_code` | **35.92%** (931 / 2,592 non-empty) |
| `succeeding_code` | 0.35% (16 / 4,578 non-empty) |

`preceding_code` frequently holds the **whole enclosing block**, comment included, rather
than only the lines before the comment. Example from the raw file: for a `// TODO(sanjay):
Merge with existing error?` comment, `preceding_code` contains the entire `SaveError`
function with that TODO inside it.

**Consequences:**

1. **Context assembly must strip the comment from the code fields**, or conditions C1–C4
   feed the model the comment twice — and for detection, a model can trivially find the
   TODO in the "context" rather than learning anything.
2. **It compounds the §5 asymmetry in the same direction.** `preceding_code` is both
   rarer *and* more contaminated. Untreated, C2p is measuring a different thing from C2s,
   and the directional result would be an artifact twice over.
3. Removal must be **normalised matching**, not exact string matching — whitespace and
   marker differences will defeat `str.replace`.

`scripts/profile_schema.py::normalise_comment` is the reference implementation. Move it
into `src/data.py` and have dedup, splits, and context assembly all call that one function.

---

## 7. Duplicates — ✅ resolved, see DEDUP_REPORT.md

| Measure | Rows | % |
|---|---|---|
| rows **sitting in** an exact-duplicate group | 6,351 | **18.10%** |
| rows **removable** (keep one per group) | 4,500 | 12.82% |
| rows in a normalised-duplicate group | 6,571 | 18.72% |
| removable, normalised | 4,676 | 13.32% |

Two different numbers for two different questions — quote 18.10% for "why splits are
group-aware", 12.82% for "what de-duplication would cost". Both are over the 5% threshold,
so **risk R1 has fired and every split is dedup-aware** (grouping key:
`src.data.normalise_comment`, 30,422 groups).

Duplication is **worse inside the positive class** (21.65% of SATD rows vs 15.94% of
NON-SATD), so leakage would have inflated exactly the class the paper is about.
**42 groups carry conflicting labels** — `//todo` is labelled REQUIREMENT ×42 and TEST ×5.
Full analysis, the keep-all decision, and the LOPO cross-project leakage table are in
[DEDUP_REPORT.md](DEDUP_REPORT.md).

The 13.31% figure quoted before the `normalise_comment` Doxygen fix is **13.32%** after it.
The fix was correct but moved the headline by 0.01 points; recorded so nobody re-opens it.

---

## 8. ✅ Token distributions

**Reproduce:** `python scripts/profile_tokens.py` → `data/TOKEN_STATS.json`
Tokenizer `microsoft/codebert-base` (RoBERTa BPE, 50,265 vocab, `model_max_length` 512) —
the one M2 actually trains with. **CodeT5 (M3) uses a different tokenizer; if the paper
reports a CodeT5 truncation rate it must be recomputed, not reused.**

Raw field lengths, in BPE tokens, no special tokens:

| Field | mean | p50 | p75 | p90 | p95 | p99 | max |
|---|---|---|---|---|---|---|---|
| `commenttext` | 52.4 | 20 | 44 | 91 | 160 | 754 | **9,641** |
| `preceding_code` | 94.0 | 3 | 87 | 223 | 352 | 945 | 13,654 |
| `succeeding_code` | 82.1 | 40 | 95 | 187 | 270 | 575 | 22,227 |

`preceding_code`'s p50 of 3 tokens is the 48.07% empty rate from §5 showing through.

### Truncation rate per context condition, at max_length 512

Includes the 2 special tokens. Windows strip the comment from the code fields first (§6).

| Condition | mean | p50 | p90 | p95 | p99 | max | **% truncated** |
|---|---|---|---|---|---|---|---|
| C0 comment only | 54.4 | 22 | 93 | 162 | 756 | 9,643 | **1.42%** (499) |
| C1 ±1 line | 60.7 | 31 | 98 | 166 | 762 | 9,643 | 1.43% (502) |
| C2 ±4 lines | 122.0 | 96 | 198 | 254 | 828 | 9,729 | 1.59% (559) |
| C3 ±16 lines | 186.3 | 126 | 399 | 538 | 944 | 9,808 | **5.63%** (1,975) |
| C4 full | 226.5 | 126 | 439 | 665 | 1,579 | 22,297 | **7.79%** (2,735) |
| C2p 4 preceding | 81.8 | 53 | 139 | 196 | 768 | 9,729 | 1.46% (512) |
| C2s 4 succeeding | 95.9 | 70 | 153 | 216 | 794 | 9,643 | 1.55% (544) |

⚠️ These windows are a **profiling estimate**, not the production assembler.
`src/context.py` (Mainul) owns the real one with symmetric token budgeting; this script
slices whole lines and truncates naively on the right, which is the pessimistic case.
Regenerate the table through `context.py` once it lands and compare.

### Three things this settles

1. **Truncation is mild, as §5 predicted — but it is never zero.** Even C0 truncates
   **1.42%**: 499 comments exceed 512 tokens on their own, one of them by 9,641. No context
   condition can reach 0% truncation, so a "% truncated" column that reads 0.00 anywhere
   is a bug, not a result.
2. **C3 and C4 have the same median (126) and differ only in the tail** — p95 538 vs 665,
   p99 944 vs 1,579, truncation 5.63% vs 7.79%. Combined with §5's line data (C3's ±16 lines
   already covers ≥ p90 of both fields), **the C3/C4 collapse Mainul's risk list predicted
   is confirmed at the token level.** Define C4 as "full, and here is how often it exceeds
   C3", or drop one. The honest framing: C4 adds context to roughly the tail 10% of rows
   and costs 2.2 extra points of truncation to do it.
3. **C2p vs C2s is comparable on length** (mean 81.8 vs 95.9, truncation 1.46% vs 1.55%),
   so the directional probe is *not* confounded by budget. Its confound is availability
   (§5) and containment (§6), both of which assembly must handle.
