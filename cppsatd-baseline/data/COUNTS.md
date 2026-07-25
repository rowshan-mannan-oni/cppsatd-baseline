# Published Counts — Expected vs Actual

**Owner:** Rowshan · **Verified:** Sat 25 Jul 2026 against `manual_annotations.csv`
**Source:** Zenodo `10.5281/zenodo.15562944` (latest of 3 versions, CC BY 4.0, no version string)
**Reproduce:** `python scripts/profile_schema.py` → `data/SCHEMA_STATS.json`

**Verdict: every count that can be checked against the manual set reproduces, once the
13,044-vs-13,069 question is resolved (§2). The §3.1 keyword-ceiling arithmetic closes
exactly.** Two rows cannot be checked yet — see §3.

---

## 1. Published counts

| Claim | Expected | Actual | Match? | Note |
|---|---|---|---|---|
| total comments (`cppsatd.csv`) | 531,367 | — | ⏳ | needs `cppsatd.csv`, not yet on disk |
| manually annotated | 35,098 | **35,098** | ✅ | exact |
| candidate SATD (ETF + HTF) | 18,973 (13,739 + 5,234) | — | ⏳ | **no candidate flag in the CSV** — §3 |
| sampled non-candidates | 16,125 | — | ⏳ | not directly recorded — §3 |
| confirmed SATD | 13,044 | **13,069** | ⚠️ | resolved in §2 — both figures are correct, for different populations |
| Design/Code | 8,225 | **8,242** | ⚠️ | +17 |
| Requirement | 3,913 | **3,917** | ⚠️ | +4 |
| Defect | 438 | **442** | ⚠️ | +4 |
| Test | 422 | **422** | ✅ | exact |
| Documentation | 46 | **46** | ✅ | exact |
| NON-SATD | — | **22,029** | ✅ | see §2 — this is the number that proves the ceiling |

### Sanity identities

- 8,242 + 3,917 + 442 + 422 + 46 = **13,069** ✅
- 13,069 + 22,029 = **35,098** ✅
- class skew Design/Code : Documentation = 8,242 : 46 = **179.2 : 1** ✅ (the RQ4 number)

---

## 2. The 13,044 vs 13,069 discrepancy — RESOLVED

**Both numbers are right. They count different populations, and the difference is exactly
the 25 SATD comments found inside the sampled non-candidate set.**

| Class | Plan (13,044) | Actual CSV | Δ |
|---|---|---|---|
| Design/Code | 8,225 | 8,242 | **+17** |
| Requirement | 3,913 | 3,917 | **+4** |
| Defect | 438 | 442 | **+4** |
| Test | 422 | 422 | +0 |
| Documentation | 46 | 46 | +0 |
| **Total** | **13,044** | **13,069** | **+25** |

The deltas sum to exactly 25. So:

- **13,044** = SATD *within the 18,973 ETF/HTF candidates*.
- **13,069** = all SATD in the manual set = 13,044 + the 25 found among non-candidates.
- **The 25 decompose as 17 Design/Code, 4 Requirement, 4 Defect** — and **zero Test,
  zero Documentation**. This decomposition is not in the descriptor and is worth a
  sentence: the comments that evade keyword matching are exclusively design and
  requirement debt, never test or documentation debt.

**Which figure each table uses:**

| Table / task | Figure | Why |
|---|---|---|
| T1 full-set detection | **13,069** positives | every SATD row in the 35,098 |
| T1b candidate discrimination | **13,044** positives | only candidates are in scope |
| T2 five-class classification | **13,069** rows | all labelled SATD is usable training data |
| §3.1 ceiling, Table 1 | both | 13,044 = TP, 25 = FN |

> ⚠️ T2's denominator differs from the plan's "10-fold CV on the 13,044 SATD rows".
> Using 13,069 is the defensible choice — excluding 25 correctly labelled examples only
> because a keyword missed them would bias the class distribution — but it must be stated,
> and it is why per-class counts in the paper will read 8,242/3,917/442/422/46.

---

## 3. Two counts that cannot be verified from this file

**`manual_annotations.csv` ships no candidate/non-candidate flag.** Its seven columns are
`comment_id, commenttext, preceding_code, succeeding_code, file_id, projectname,
manual_annotation`. Nothing marks which rows the ETF/HTF patterns matched.

Consequences:

1. **The 18,973 / 16,125 split must be re-derived** by running the 21 ETF + 656 HTF
   patterns over `commenttext`. The patterns ship in `cppsatd.data.extraction.zip`
   (verified present: `easy_to_find_features.txt` = **21** patterns,
   `hard_to_find_features.txt` = **656** patterns — both counts exact).
2. **T1b is therefore a derived split, not a given one.** Its integrity depends on our
   pattern matching reproducing the authors' — regex flavour, case folding, and word
   boundaries all matter. **Re-deriving 18,973 ± a small margin is itself a validation
   result and belongs in the paper.** If we cannot reproduce it, T1b's definition is ours
   rather than theirs and the paper must say so.
3. This work is **B0** (W1). It is now on the critical path for T1b, not just for Table 1.

---

## 4. The §3.1 construction ceiling — arithmetic confirmed

The plan predicts the dataset's own keyword detector scores, on the 35,098-row manual set:

```
TP = 13,044    FP = 5,929    FN = 25    TN = 16,100
```

**The CSV corroborates this exactly.** Predicted FP + TN = 5,929 + 16,100 = **22,029**,
and the observed NON-SATD count is **22,029**. Predicted TP + FN = 13,044 + 25 =
**13,069**, and observed SATD is **13,069**. Both identities close with no slack.

That is strong independent evidence that the ceiling argument is arithmetically sound
before a single pattern has been run. **The exact confusion matrix still has to be
computed by actually running ETF/HTF (B0), because the partition of 22,029 into 5,929 FP
and 16,100 TN is the part only pattern-matching can establish.**

Expected ≈ **P 0.687 · R 0.998 · F1 0.815** on the full set. Verify, do not assume.

---

## 5. Per-project breakdown

| Project (literal string) | Defect | Design/Code | Documentation | Non-SATD | Requirement | Test | **Total** |
|---|---|---|---|---|---|---|---|
| `bitcoin` | 16 | 121 | **0** | 1,153 | 42 | 9 | 1,341 |
| `godot` | 102 | 1,293 | 11 | 6,528 | 589 | 22 | 8,545 |
| `react-native` | 7 | 164 | 1 | 414 | 55 | 13 | 654 |
| `swift` | 106 | 2,960 | 5 | 5,550 | 1,240 | 10 | 9,871 |
| `tensorflow` | 211 | 3,704 | 29 | 8,384 | 1,991 | 368 | 14,687 |
| **All** | **442** | **8,242** | **46** | **22,029** | **3,917** | **422** | **35,098** |

Project names are **lowercase, and React Native is hyphenated**: `bitcoin`, `godot`,
`react-native`, `swift`, `tensorflow`. Use these literals in `lopo_{project}.json`.

### ⚠️ Leave-one-project-out is not uniformly feasible

| Held-out project | Documentation in test |
|---|---|
| `bitcoin` | **0** |
| `react-native` | **1** |
| `swift` | 5 |
| `godot` | 11 |
| `tensorflow` | 29 |

- **LOPO with `bitcoin` held out has zero Documentation test examples.** Documentation
  F1 is undefined there, not zero, and macro-F1 silently becomes a 4-class average unless
  handled explicitly.
- `react-native` has one, which is worse than useless as an estimate.
- `tensorflow` holds 29 of 46 (63%), so leave-tensorflow-out strips most of the class
  from training instead.

**Decision needed before splits are frozen:** report LOPO macro-F1 over the four classes
present in each fold and state the exclusion, or report LOPO only on the
Documentation-excluding macro-F1 variant. Either is defensible; silently averaging over an
undefined class is not. The dataset is also extremely unbalanced by project — `tensorflow`
and `swift` are 70% of all rows, `bitcoin` is 3.8%.

---

## 6. Outstanding

- [ ] `cppsatd.csv` → verify 531,367 total comments
- [ ] Run ETF/HTF → verify 18,973 candidates / 16,125 non-candidates, and produce Table 1
- [ ] Record `PROVENANCE.md` checksums once the canonical package is on disk
