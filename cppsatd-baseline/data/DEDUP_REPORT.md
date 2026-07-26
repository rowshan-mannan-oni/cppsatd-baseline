# Deduplication Report

**Owner:** Rowshan · **Status:** ✅ complete, Sun 26 Jul 2026
**Reproduce:** `python scripts/dedup_report.py` → `data/DEDUP_STATS.json`
**Consumed by:** `src/splits.py` (grouping key), Threats to Validity → Internal

> **Verdict: risk R1 has FIRED. 18.10% of rows sit in an exact-duplicate group and
> 12.82% are removable duplicates — both far over the 5% threshold. Splits are
> dedup-aware. Every split in `data/splits/` was built group-aware and is asserted
> leak-free in `tests/test_splits.py`.**

Why this mattered: CASTI's de-duplication removed ~43% of their working set and *changed
their conclusions*. Five large C++ repos share enormous amounts of boilerplate, and an
exact-duplicate `commenttext` straddling train/test silently inflates every number the
team produces for six weeks.

---

## 0. Read the percentage carefully — there are two of them

The two numbers below are both correct and they answer different questions. Quoting the
wrong one in the paper is an easy way to be wrong in print.

| Measure | Rows | % of 35,098 | What it means |
|---|---|---|---|
| Rows **sitting in** a duplicate group | 6,351 | **18.10%** | how much of the set is exposed to leakage — **the number that decides whether splits must be group-aware** |
| Rows **removable** (keep one per group) | 4,500 | **12.82%** | how much would be lost by de-duplicating — the number that decides denominators |

The 12.82% quoted in earlier notes is the *removable* rate. Use 18.10% when arguing that
splits had to be group-aware, and 12.82% when discussing what de-duplication would cost.

---

## 1. Exact duplicates on raw `commenttext`

| Scope | Rows | Groups | Rows in groups | % in groups | Removable | % removable |
|---|---|---|---|---|---|---|
| Manual set | 35,098 | 1,851 | 6,351 | **18.10%** | 4,500 | 12.82% |
| Candidates (19,204) | 19,204 | 1,430 | 3,847 | **20.03%** | 2,417 | 12.59% |
| SATD only (13,069) | 13,069 | 1,020 | 2,830 | **21.65%** | 1,810 | 13.85% |
| NON-SATD (22,029) | 22,029 | 830 | 3,512 | 15.94% | 2,682 | 12.18% |
| Cross-project (≥2 projects) | — | 47 | 415 | 1.18% | — | — |

**Duplication is worse inside the positive class than outside it** — 21.65% of SATD rows
are duplicated versus 15.94% of NON-SATD. Leakage would therefore have inflated recall on
exactly the class the paper is about. This is the single strongest argument for the
group-aware split and it belongs in Threats → Internal.

Largest exact-duplicate groups:

| Count | Projects | Label(s) | Comment text |
|---|---|---|---|
| 298 | tensorflow | NON-SATD ×298 | `// from @llvm-project` |
| 233 | tensorflow | NON-SATD ×233 | `// namespace tensorflow` |
| 183 | **all five** | NON-SATD ×183 | `// namespace` |
| 88 | tensorflow | NON-SATD ×88 | `// namespace tflite` |
| 72 | tensorflow | NON-SATD ×72 | `// namespace xla` |
| 55 | tensorflow | NON-SATD ×55 | `// namespace gpu` |
| 46 | react-native | NON-SATD ×46 | Meta MIT licence header |
| 38 | swift | DESIGN/CODE ×38 | `// FIXME this drops the error on the floor.` |
| 38 | swift | DESIGN/CODE ×38 | `// FIXME: Verify ExtInfo state is correct, not working by accident.` |
| 37 | tensorflow | REQUIREMENT ×37 | `// A special GPU kernel for int32. // TODO(b/25387198): Also enable int32 in device memory…` |

The head of the distribution is closing-brace annotations (`// namespace …`) and licence
banners, as expected. **But the 8th, 9th and 10th entries are SATD**: two Swift `FIXME`s
repeated 38 times each and a TensorFlow `TODO` repeated 37 times. Those are copy-pasted
debt admissions, and without group-aware splits a model would have seen them in training
and been rewarded for recognising them at test time.

Largest single group is 298 rows = **0.85%** of the set, so no group is large enough to
distort a 70/15/15 split when placed whole on one side.

---

## 2. Near-duplicates (normalised)

Normalisation is `src.data.normalise_comment` — the same function `src/splits.py` calls,
so the dedup boundary and the split boundary cannot drift apart. Lowercase, collapse
whitespace, strip `//` `///` `//!` `//!<` `/*` `/**` `/*!` `*/` `*` markers.

| Scope | Rows | Groups | Rows in groups | % in groups | Removable | % removable |
|---|---|---|---|---|---|---|
| Manual set | 35,098 | 1,895 | 6,571 | **18.72%** | 4,676 | **13.32%** |
| Candidates | 19,204 | 1,450 | 3,938 | 20.51% | 2,488 | 12.96% |
| SATD only | 13,069 | 1,032 | 2,887 | 22.09% | 1,855 | 14.19% |
| Cross-project | — | 69 | 556 | 1.58% | — | — |

Normalisation adds only 0.62 points over exact matching (18.10% → 18.72%). The duplicates
in this corpus are overwhelmingly *literal* copy-paste, not paraphrase.

> The 13.31% figure in earlier notes was computed with the buggy `normalise_comment` that
> left Doxygen `!` markers behind. Recomputed with the fix it is **13.32%** — the bug moved
> the number by 0.01 points. The fix was still right (it was splitting genuinely identical
> Doxygen comments into separate groups, worst on Godot and Bitcoin), it simply did not
> move the headline. **Recorded here so nobody re-opens it.**

**Grouping key for splits: the normalised form**, because it is the strictly broader
boundary — every exact group is contained in a normalised group, so grouping on the
normalised form is leak-free with respect to both. 30,422 groups over 35,098 rows.

---

## 3. Conflicting labels within duplicate groups

Identical text carrying different labels is a **label-quality finding**, not just a
cleaning step.

| Conflict type | Exact groups | Exact rows | Normalised groups | Normalised rows |
|---|---|---|---|---|
| Same text, SATD vs NON-SATD | **8** | 26 | **8** | 29 |
| Same text, different 5-class type | **34** | 153 | **34** | 177 |

**42 of 30,422 normalised groups (0.14%) are internally inconsistent.** That is a low rate
and it is worth saying so — the source annotation is good. But the conflicts are
systematic, not random, and they land on the two decisions the paper cares most about.

Binary conflicts (SATD vs NON-SATD on identical text):

| Comment | Labels | Projects |
|---|---|---|
| `/* unused */` | DESIGN/CODE ×2, NON-SATD ×3 | godot, react-native |
| `// ?` | DESIGN/CODE ×4, NON-SATD ×1 | godot, swift, tensorflow |
| `// static?` | DESIGN/CODE ×3, NON-SATD ×1 | swift |
| `// namespace refactoring` | DESIGN/CODE ×2, NON-SATD ×2 | swift |
| `// Required to document import options in the class reference.` | DOCUMENTATION ×2, NON-SATD ×1 | godot |

Five-class conflicts, the larger group:

| Comment | Labels | Projects |
|---|---|---|
| `//todo` | **REQUIREMENT ×42, TEST ×5** | godot, react-native, swift, tensorflow |
| `// TODO(b/123753214): See comment in dataset_ops.cc.` | DESIGN/CODE ×20, REQUIREMENT ×1 | tensorflow |
| `/*FIXME*/` | DESIGN/CODE ×5, **REQUIREMENT ×8** | swift |
| `// FIXME:` | DESIGN/CODE ×8, REQUIREMENT ×2 | godot, swift |
| `// ???` | DESIGN/CODE ×2, REQUIREMENT ×2 | godot, tensorflow |

**The finding worth a paragraph.** Every one of these is a *contentless* marker — `//todo`,
`/*FIXME*/`, `// ?`, `// ???`, `// static?`. The comment carries no information about
which kind of debt it is, so the annotator had to infer the type from the surrounding
code. Bare `//todo` is labelled REQUIREMENT 42 times and TEST 5 times by the same
annotation process. Two consequences the paper should state plainly:

1. **There is an irreducible error floor on T2 for contentless comments.** A comment-only
   model (condition C0) cannot possibly resolve `//todo` into the right class — the
   information is not in the input. This is a ceiling on C0, and it is a *quantified* one.
2. **It is a direct, pre-registered prediction for RQ3.** If code context is worth
   anything, it is worth exactly this: it is the only signal that can disambiguate these
   rows. Mainul should evaluate C0 vs the context conditions on this subset specifically —
   177 rows is small but it is the cleanest possible test of whether context helps.

The source dataset used a single first annotator for type labels; this is consistent with
that, and it belongs in Threats → Internal alongside the citation.

---

## 4. Decision

- [x] Exact-duplicate rate is **18.10%** of the manual set by rows-in-groups, **12.82%**
      removable. Both are over 5%.
- [x] **> 5% → splits ARE dedup-aware.** Grouping key: `src.data.normalise_comment(commenttext)`.
      Every duplicate group lands entirely on one side of every split, asserted by
      `tests/test_splits.py::test_parts_are_disjoint` and the group-overlap check inside
      `src/splits.py::check_disjoint_and_grouped`.
- [x] **Keep-or-drop: KEEP ALL ROWS, split group-aware.** Rationale:
      - Dropping 4,676 rows would cost **14.19% of the SATD class** and hit the rare
        classes hardest, on a dataset that already has 46 Documentation examples. The
        skew is the subject of RQ4; making it worse to fix a leakage problem that a
        group-aware split already solves is a bad trade.
      - Repetition is a real property of the corpus. A model deployed on TensorFlow will
        meet `// from @llvm-project` 298 times. Down-weighting it in *training* is a
        modelling choice; deleting it from the *test distribution* changes what is being
        measured.
      - The published counts (35,098 / 19,204 / 13,069) stay intact, so every table in the
        paper uses the denominators a reviewer will compute from the CSV.
      - Group-aware splitting removes the leakage — which is the actual risk — without
        any of that cost.
- [x] **Denominators after the decision: T1 = 35,098 · T1b = 19,204 · T2 = 13,069.**
      Unchanged, by construction. (T1b is 19,204 not 18,973 because the candidate flag is
      re-derived; see COUNTS.md §3. T2 is 13,069 not 13,044; see COUNTS.md §2.)

**Residual leakage we did NOT eliminate, and cannot.** LOPO partitions by project *by
definition*, and 69 normalised duplicate groups (556 rows, 1.58%) span projects. Making
LOPO group-aware would mean not partitioning by project, which is not LOPO. Instead every
`lopo_*.json` carries both `test` and `test_clean`, the latter dropping test rows whose
group also appears in the training projects:

| Held out | Test rows | Clean | Leaked | % |
|---|---|---|---|---|
| `bitcoin` | 1,341 | 1,311 | 30 | 2.24% |
| `godot` | 8,545 | 8,428 | 117 | 1.37% |
| `react-native` | 654 | 633 | 21 | 3.21% |
| `swift` | 9,871 | 9,816 | 55 | 0.56% |
| `tensorflow` | 14,687 | 14,354 | 333 | 2.27% |

**Report `test_clean` as the primary LOPO number** and the pair as a measure of how much
cross-project boilerplate is doing the work. All five are under 3.3%, so the two should
agree closely; if they ever diverge, that divergence is itself the result.

---

## 5. What goes in the paper

Threats to Validity → **Internal**, one paragraph:

> 18.1% of comments in CppSATD occur in an exact-duplicate group, rising to 21.7% within
> the SATD class. Random splitting would place identical comments on both sides of the
> train/test boundary and inflate every reported score. All splits in this work are
> therefore group-aware on the normalised comment text, with duplicate groups constrained
> to a single partition; we retain all rows rather than de-duplicating, since removal
> would cost 14.2% of the positive class and distort the class distribution that RQ4
> studies. Leave-one-project-out cannot be made group-aware without ceasing to be
> leave-one-project-out; we report the cross-project duplicate rate per fold (0.6–3.2%)
> and evaluate on the duplicate-free subset.

Plus a sentence in Threats → **Construct** on the 42 conflicting-label groups and the
`//todo` → {REQUIREMENT ×42, TEST ×5} example, tied to the single-first-annotator design
of the source dataset.
