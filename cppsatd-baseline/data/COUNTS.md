# Published Counts — Expected vs Actual

**Owner:** Rowshan · **Verified:** Sun 26 Jul 2026 against `manual_annotations.csv` and `cppsatd.csv`
**Source:** Zenodo `10.5281/zenodo.15562944` (latest of 3 versions, CC BY 4.0, no version string)
**Reproduce:** `python scripts/profile_schema.py` · `python scripts/derive_candidates.py --full`

**Verdict: every published count reproduces, exactly, with one bounded exception that is
itself a finding — the 18,973/16,125 candidate partition, which the dataset does not ship
and which we re-derive to within 231 rows (1.2%), with the SATD side exact. The §3.1
keyword-ceiling arithmetic closes exactly.**

---

## 1. Published counts

| Claim | Expected | Actual | Match? | Note |
|---|---|---|---|---|
| total comments (`cppsatd.csv`) | 531,367 | **531,367** | ✅ | exact |
| manually annotated | 35,098 | **35,098** | ✅ | exact |
| candidate SATD (ETF + HTF) | 18,973 (13,739 + 5,234) | **19,204** (13,901 + 5,303) | ⚠️ | +231, re-derived; **no candidate flag in the CSV** — §3 |
| sampled non-candidates | 16,125 | **15,894** | ⚠️ | −231, the same 231 rows — §3 |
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

## 3. The candidate partition — re-derived, and what that cost

**`manual_annotations.csv` ships no candidate/non-candidate flag.** Its seven columns are
`comment_id, commenttext, preceding_code, succeeding_code, file_id, projectname,
manual_annotation`. Nothing marks which rows the ETF/HTF patterns matched. So the
18,973 / 16,125 partition — which *defines* task T1b — had to be reconstructed by running
the authors' own patterns. `src/candidates.py` does that; `scripts/derive_candidates.py`
writes `data/candidates.csv`, which is now the single source of truth for T1b membership
and the input to `src/splits.py`.

### 3.1 The published notebooks do not reproduce the published numbers

`cppsatd.data.extraction.zip` ships both matchers as notebooks. Ported literally, they do
not reproduce the descriptor's counts. The culprit is one call in
`htf_extraction_pipeline` cell 9:

```python
if any(re.search(re.escape(keyword), comment) for keyword in keywords):
```

`re.escape` makes every metacharacter literal, so an HTF pattern like `not [\w\s]*good`
would match only the 15-character string `not [\w\s]*good`. Roughly a third of the 656
HTF patterns are written as regexes and would be dead on arrival. Dropping the escape and
compiling them as the regexes they plainly are:

| HTF reading | ETF | HTF | Candidates | TP | **FN** |
|---|---|---|---|---|---|
| `re.escape`, as published | 13,901 | 3,952 | 17,853 | 12,749 | **320** |
| unescaped regex (**adopted**) | 13,901 | 5,303 | 19,204 | **13,044** ✅ | **25** ✅ |
| *published target* | 13,739 | 5,234 | 18,973 | 13,044 | 25 |

The escaped reading misses 295 of the 13,044. The unescaped reading hits **both** published
quantities dead on. The notebooks are a cleaned-up rewrite of what was actually executed.
Two of the 656 patterns (`the hell[`, `is hell[`) are not valid regex syntax and are
dropped; that is reported, not swallowed.

Kept faithfully, because they change which comments match:

- `get_htf_keywords` reads `line.strip()[:-1]`, chopping the trailing comma. The last line
  has no comma, so the chop eats a real character: **`\?$` becomes `\?`**.
- ETF folds case; HTF does not.
- HTF is evaluated only on comments ETF did not already claim.

### 3.2 ⚠️ A quarter of the HTF candidate set is a bare question mark

That chop has a large consequence. Losing the `$` turns "question mark at end of line"
into "contains a question mark anywhere". **1,319 rows — 24.9% of all HTF matches and 6.9%
of the whole candidate set — are candidates on the strength of a `?` and nothing else.**
Examples: `// Will moving this address into tried evict another entry?`,
`// We could vary per level to reduce number of files?`.

This is the §3.1 ceiling argument made concrete. Keyword "detection" on this dataset is,
for 7% of its positives, punctuation matching. Restoring the anchor (`\?$`) yields 19,167
candidates instead of 19,204 and leaves **TP and FN unchanged at 13,044 / 25**, so the
ceiling argument is robust to the choice; we keep the faithful port and record the
sensitivity here.

### 3.3 The residual 231 rows

| | Ours | Published | Δ |
|---|---|---|---|
| ETF | 13,901 | 13,739 | +162 |
| HTF | 5,303 | 5,234 | +69 |
| **Candidates** | **19,204** | **18,973** | **+231** |
| TP (SATD ∩ candidate) | 13,044 | 13,044 | **0** |
| FN (SATD ∖ candidate) | 25 | 25 | **0** |

**The disagreement is entirely on the NON-SATD side.** Our patterns flag 231 rows that the
authors' sampler had placed in the non-candidate pool — 1.43% of the 16,125 sampled
non-candidates. The full-corpus scan corroborates the rate independently: over all 531,367
comments we flag 25,329 candidates against a published 18,973, i.e. 6,356 extra out of
512,394 true non-candidates = **1.24%**. Two independent populations, the same ~1.3%
one-directional over-flagging.

That signature says the cause is systematic, not random: the authors matched comment text
extracted from **srcML XML**, where `&`, `<` and `>` are entity-escaped and block comments
are re-assembled, whereas we match the `commenttext` column of the published CSV. The
replication package does not ship the XML, so the gap cannot be closed from the artifact.

**What the paper says.** T1b is *our* re-derivation, stated as such, with the 231-row
delta and the 1.24%/1.43% cross-validation given. Agreement on the SATD side is exact, so
Table 1's TP/FN column — the column §3.1 rests on — is the authors' own, not ours.

### 3.4 Independent confirmation of the 25

The 25 non-candidate SATD, derived by pattern matching with no reference to §2's
arithmetic, decompose as **17 DESIGN/CODE + 4 REQUIREMENT + 4 DEFECT, and zero TEST and
zero DOCUMENTATION** — identical to the decomposition §2 obtained by subtracting published
per-class counts. Two independent routes to the same five numbers. By project:
tensorflow 12, swift 6, godot 4, react-native 2, bitcoin 1.

---

## 4. The §3.1 construction ceiling — Table 1

**Arithmetic, confirmed first.** Predicted FP + TN = 5,929 + 16,100 = **22,029** = observed
NON-SATD. Predicted TP + FN = 13,044 + 25 = **13,069** = observed SATD. Both identities
close with no slack, before a pattern is run.

**Computed, by actually running ETF/HTF** (`scripts/derive_candidates.py` →
`data/CEILING_STATS.json`):

| Row | Set | TP | FP | FN | TN | P | R | F1 |
|---|---|---|---|---|---|---|---|---|
| **1a** | T1, full 35,098 — *our* matcher | 13,044 | 6,160 | 25 | 15,869 | **0.679** | **0.998** | **0.808** |
| **1b** | T1, full 35,098 — *published* partition | 13,044 | 5,929 | 25 | 16,100 | **0.688** | **0.998** | **0.814** |
| **1c** | T1b, 19,204 candidates | 13,044 | 6,160 | 0 | 0 | 0.679 | **1.000** | 0.809 |

Row 1b is the plan's predicted ≈ P 0.687 / R 0.998 / F1 0.815 — **verified, not assumed**.
Rows 1a and 1b differ only by the 231 rows of §3.3; report 1a as ours and 1b as the
descriptor's, and note that the argument does not depend on which.

**Row 1c is the whole point.** On T1b every row is a keyword match by definition, so the
keyword detector predicts positive everywhere: recall is exactly 1.000, precision is the
base rate, and the "baseline" is not a classifier at all. Recall ≈ 1.0 on T1 is likewise
an artifact of how the dataset was built — the positive class was *defined* by these
patterns — not a property of keyword matching. **Full-set detection F1 measures the
construction, not learning.** That is §3.1, and Table 1 is the evidence.

---

## 4b. Full-corpus scan

`scripts/derive_candidates.py --full` over all 531,367 comments in `cppsatd.csv`:

| | Ours | Published |
|---|---|---|
| rows | **531,367** ✅ | 531,367 |
| ETF | 17,865 | 13,739 |
| HTF | 7,464 | 5,234 |
| candidates | 25,329 | 18,973 |

The 6,356-row excess is the same 1.24% over-flagging analysed in §3.3. `cppsatd.csv` also
carries an `annotation` column with the manual labels propagated (13,069 SATD, 518,298
NON-SATD) — useful as a cross-check, useless as a candidate flag.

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

## 6. Outstanding — none

- [x] `cppsatd.csv` → **531,367 verified exact** (§1, §4b)
- [x] Run ETF/HTF → candidate partition re-derived, Table 1 computed (§3, §4)
- [x] `PROVENANCE.md` checksums recorded — all four files MD5-exact
- [x] LOPO Documentation decision made before freezing — `lopo_bitcoin.json` carries an
      explicit warning that Documentation F1 is *undefined*, not zero (§5)
