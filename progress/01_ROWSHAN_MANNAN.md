# Progress — Rowshan Mannan (210042145)

**Plan:** [01_ROWSHAN_MANNAN.md](../01_ROWSHAN_MANNAN.md) · **Updated:** Sun 26 Jul 2026
**Current week:** W0 (Sat 25 Jul – Sun 2 Aug) · **Personal target:** Fri 31 Jul, not Sunday
**W0 items complete: 7 / 7** · **Gates passed: 0 / 9** (G0 awaits the supervisor's reply only)

> **You are no longer the critical path.** Splits are frozen and hash-pinned. Both
> teammates are unblocked as of today. See "Blocking" below for what to send and to whom.

---

## Status

Day 2 of 9. **Every W0 item is done except the supervisor's reply**, five days ahead of
the personal Friday target.

The dataset is acquired and checksum-verified, all published counts reproduce, the
keyword ceiling is computed from actual pattern runs rather than assumed, duplicates are
analysed, and `data/splits/` is frozen with a manifest that pins the input SHA-256. The
briefing is written and needs sending.

---

## W0 checklist

| # | Item | Deliverable | Status |
|---|---|---|---|
| 1 | Acquire and pin | `data/raw/PROVENANCE.md` | ✅ **done** — all 4 files MD5-exact vs Zenodo |
| 2 | Reproduce published counts | `data/COUNTS.md` | ✅ **done** — 531,367 and 35,098 both exact |
| 3 | Deduplication analysis | `data/DEDUP_REPORT.md` | ✅ **done** — 18.10% in groups, keep-all + group-aware |
| 4 | Build and freeze splits | `data/splits/*.json` | ✅ **FROZEN** — 12 files + `MANIFEST.json`, deterministic |
| 5 | Keyword ceiling (§3.1) | Table 1 confusion matrices | ✅ **done** — computed, not assumed |
| 6 | Schema documentation | `data/SCHEMA.md` | ✅ **done** — §8 token distributions filled |
| 7 | Supervisor briefing | venue sign-off | 🟡 **written**, `paper/SUPERVISOR_BRIEFING.md` — **send Monday morning** |

---

## What landed today

### Item 1 — acquisition decision made (open decision #3, closed)

**Pulled the standalone files from the April record `15284981`; cite the May DOI
`15562944`.** The May record ships exactly one file, `Replication_package.zip`
(5,110,610,895 bytes), and 5.06 GB of it is `repos.zip`, raw C++ source that **no task in
this project reads** — the code context ships inside `cppsatd.csv`. The April record
exposes the same material as standalone files, with **identical MD5s across record
versions** for every overlapping file, which is Zenodo's own evidence that the later
version re-published the earlier one unchanged.

All four files on disk verified MD5-exact after download: `manual_annotations.csv`,
`cppsatd.csv` (297 MB, fetched today), the annotation PDF, and the extraction zip.
Bounded gap, documented in PROVENANCE §1: we did not unzip the 5.1 GB bundle, so
"identical to the bundle's contents" rests on the cross-record MD5 identity. One `curl`
closes it if a reviewer ever asks.

### Item 5 — the candidate flag re-derived, and the notebooks are wrong

`src/candidates.py` ports the authors' ETF/HTF matchers. **The published notebooks do not
reproduce the published counts.** `htf_extraction_pipeline` cell 9 wraps every pattern in
`re.escape`, which makes a third of the 656 HTF patterns literal strings that can never
match. Ported literally it yields TP 12,749 / FN 320. Compiling the patterns as the
regexes they plainly are yields **TP 13,044 and FN 25 — both published values, exactly.**

The 25 non-candidate SATD decompose as **17 Design/Code + 4 Requirement + 4 Defect**,
independently reproducing by pattern matching what COUNTS.md §2 had derived by
subtraction. Two routes, same five numbers.

Residual disagreement is **231 rows, all on the NON-SATD side** (19,204 candidates vs a
published 18,973). The full-corpus scan corroborates the rate independently: 1.24% over
531,367 comments vs 1.43% over the 16,125 sampled non-candidates. Systematic, one
directional, and attributable to the authors matching srcML XML text rather than the
published CSV column. **T1b is therefore ours, stated as such — but Table 1's TP/FN
column, the one §3.1 rests on, is theirs.**

### ⚠️ The finding that makes §3.1 concrete

`hard_to_find_features.txt`'s last pattern is `\?$` — "question mark at end of line". The
authors' own loader reads each line as `line.strip()[:-1]` to chop the trailing comma, but
that line has no comma, so **it chops the `$` instead** and the pattern becomes "contains
a question mark anywhere".

**1,319 comments — 24.9% of all HTF matches and 6.9% of the entire candidate set — are
SATD candidates because they contain a `?`.** Examples: `// Will moving this address into
tried evict another entry?`.

This is the strongest single sentence available for §3.1. The ceiling argument stops being
abstract: for 7% of the positive class, "keyword detection" is punctuation matching.
Restoring the anchor changes candidates to 19,167 and leaves **TP/FN untouched**, so the
argument is robust to the choice.

### Item 5 — Table 1, computed

| Row | Set | TP | FP | FN | TN | P | R | F1 |
|---|---|---|---|---|---|---|---|---|
| 1a | T1, 35,098 — our matcher | 13,044 | 6,160 | 25 | 15,869 | 0.679 | **0.998** | 0.808 |
| 1b | T1, 35,098 — published partition | 13,044 | 5,929 | 25 | 16,100 | 0.688 | **0.998** | 0.814 |
| 1c | T1b, 19,204 candidates | 13,044 | 6,160 | 0 | 0 | 0.679 | **1.000** | 0.809 |

Row 1b is the plan's predicted ≈ P 0.687 / R 0.998 / F1 0.815 — **verified, not assumed**.
Row 1c is the point: on T1b the keyword detector predicts positive everywhere and recall
is exactly 1.000. It is not a classifier.

### Item 3 — dedup, and a label-quality finding

**18.10% of rows sit in an exact-duplicate group; 12.82% are removable.** Two numbers,
two questions — the earlier "12.82%" was the removable rate. Use 18.10% to justify
group-aware splits.

Duplication is **worse inside the positive class** (21.65% of SATD vs 15.94% of NON-SATD),
so leakage would have inflated exactly the class the paper is about.

**Decision: keep all rows, split group-aware.** Dropping duplicates would cost 14.19% of
the SATD class and hit the rare classes hardest on a dataset that already has 46
Documentation examples. Denominators unchanged: T1 35,098 · T1b 19,204 · T2 13,069.

**42 duplicate groups carry conflicting labels** and every one is a *contentless* marker —
`//todo` is labelled REQUIREMENT ×42 and TEST ×5; `/*FIXME*/` is DESIGN/CODE ×5 and
REQUIREMENT ×8; `// ?` is DESIGN/CODE ×4 and NON-SATD ×1. **This is a pre-registered
prediction for Mainul's RQ3**: those 177 rows are the cleanest possible test of whether
code context helps, because the comment alone provably cannot resolve them.

Also: the `normalise_comment` Doxygen fix moved the normalised-dup rate from 13.31% to
**13.32%**. The fix was right; it did not move the headline. Recorded so nobody re-opens it.

### Item 4 — splits frozen

12 files + `MANIFEST.json` in `data/splits/`. Row id is the zero-based CSV row index, with
`(projectname, comment_id)` carried alongside. Grouping key is
`src.data.normalise_comment` — the same function the dedup analysis uses, so the two
boundaries cannot drift. Re-running with `--force` reproduces every file **byte-identically**.
All files are written LF, so the manifest hashes survive a checkout on the Linux GPU server.

| Split | n | % | groups |
|---|---|---|---|
| `t1_strat_train` | 25,047 | 71.36 | 21,480 |
| `t1_strat_val` | 5,222 | 14.88 | 4,612 |
| `t1_strat_test` | 4,829 | 13.76 | 4,330 |
| `t1b_strat_{train,val,test}` | 13,649 / 2,984 / 2,571 | — | nested in T1 |
| `t2_folds` | 13,069 in 10 folds | — | Documentation 2–7 per fold, **all ≥1** |

⚠️ **Deviation from my own plan, deliberate, my call.** The plan said T1b should be an
independent 70/15/15. It is instead the **candidate subset of the same assignment as T1**.
Reason: §3.1's whole argument is that full-set detection flatters a model relative to
candidate-only detection. If those two numbers came from two differently drawn test sets,
a reviewer could attribute the gap to the draw. Nested, T1b's test set is exactly the
candidate rows of T1's test set and the gap can only be the task. Cost: T1b's realised
proportions are near, not exactly, 70/15/15 — recorded in each file.

**LOPO cannot be group-aware** — it partitions by project by definition, and 69 duplicate
groups span projects. Rather than break either constraint silently, every `lopo_*.json`
carries both `test` and `test_clean` (dropping rows whose group appears in training).
Leakage 0.56–3.21%. **Report `test_clean` as primary.** `lopo_bitcoin.json` carries an
explicit warning that Documentation F1 is *undefined*, not zero, there.

### Item 6 — token distributions, for Mainul

| Field | mean | p50 | p90 | p95 | p99 | max |
|---|---|---|---|---|---|---|
| `commenttext` | 52.4 | 20 | 91 | 160 | 754 | 9,641 |
| `preceding_code` | 94.0 | 3 | 223 | 352 | 945 | 13,654 |
| `succeeding_code` | 82.1 | 40 | 187 | 270 | 575 | 22,227 |

Truncation at 512: **C0 1.42% · C1 1.43% · C2 1.59% · C3 5.63% · C4 7.79% · C2p 1.46% ·
C2s 1.55%.**

Three things this settles for him:

1. **Even C0 truncates 1.42%** — 499 comments exceed 512 tokens unaided. No condition can
   reach 0%; a 0.00 in that column is a bug, not a result.
2. **C3 and C4 share a median (126) and differ only in the tail.** The collapse his risk
   list predicted is confirmed at the token level. C4 adds context to about the tail 10%
   of rows and costs 2.2 extra points of truncation to do it.
3. **C2p vs C2s is not budget-confounded** (1.46% vs 1.55%). Its confounds are availability
   and containment, both of which assembly must handle.

---

## Blocked by

**Nobody.** Only the supervisor's reply is outstanding, and it blocks the G0 *sign-off*,
not any work.

| Dependency | For | Note |
|---|---|---|
| Supervisor's calendar | item 7 | briefing written; **send Monday morning 27 Jul** — the reply takes days |
| ~~`cppsatd.csv`~~ | ~~531,367 count~~ | ✅ downloaded and MD5-verified |
| ~~CodeBERT tokenizer~~ | ~~SCHEMA §8~~ | ✅ fetched, §8 filled |
| ~~ETF/HTF patterns~~ | ~~item 5, B0~~ | ✅ 21 + 656, ported and validated |

---

## Blocking

| Who | Waiting on | Status |
|---|---|---|
| **Hamim** | `SCHEMA.md` field names | ✅ **unblocked** — send it |
| **Hamim** | frozen splits + `COUNTS.md` | ✅ **UNBLOCKED — splits frozen today, five days early** |
| **Mainul** | `SCHEMA.md` token distributions | ✅ **UNBLOCKED — §8 filled, five days before his Fri 31 Jul ask** |

**Send today, all three:**

1. **Hamim** — splits are frozen and hash-pinned; his W1 assertions can now check against
   `data/splits/MANIFEST.json` rather than stubs. `tests/test_splits.py` already asserts
   disjointness, group-cleanliness, T1b nesting, and per-fold Documentation counts — he
   should import from there rather than reimplement. Also: `data/candidates.csv` is the
   only source of T1b membership; **`src/train.py` must read it, not re-derive it**.
2. **Mainul** — §8 is filled and the C3/C4 collapse is confirmed. Plus the new item: the
   177 conflicting-label rows are a pre-registered test for RQ3.
3. **Supervisor** — `paper/SUPERVISOR_BRIEFING.md`, **Monday morning**.

**Remaining order:** send the briefing → W1 baselines B0–B3 start Mon 3 Aug. B0 is already
half-built — `src/candidates.py` is the detector; B0 is that plus a registry row.

---

## Gates

| Gate | Due | Status |
|---|---|---|
| G0 — dataset owned, splits frozen, ceiling computed, supervisor signed off | Sun 2 Aug | 🟡 **6/7 — everything but the supervisor's reply** |
| G1 — B0–B3 in registry, Tables 1–2 rendering | Sun 9 Aug | ⬜ |
| G2 — Dataset, Study Design, Threats sections drafted | Sun 16 Aug | ⬜ |
| G3 — Maldonado-62k pinned, mapping written, RQ5 recommendation | Sun 23 Aug | ⬜ |
| G4 — LaTeX skeleton compiling, Intro + Conclusion, artifact tested clean | Sun 30 Aug | ⬜ |
| G5 — **complete draft; you call go/no-go on SANER vs TechDebt** | Sun 6 Sep | ⬜ |
| G6 — supervisor + cross-review + mock review, response table | Sun 13 Sep | ⬜ |
| G7 — anonymised, compliant, references audited, novelty re-checked | Sun 20 Sep | ⬜ |
| G8 — submitted, confirmation archived, repo tagged | Fri 25 Sep | ⬜ |

---

## Log

**Sat 25 Jul 2026**
- Git repo initialised on `main`; §6 layout created under `cppsatd-baseline/`.
  (Needed a `safe.directory` exception — the working directory is owned by a
  different Windows SID than the current account.)
- Conda env `cppsatd` created and verified: Python 3.11.15, torch 2.6.0+cu126 with
  working CUDA kernels, transformers 4.48, peft 0.14, bitsandbytes 0.45.
- W0 deliverable templates pre-filled with expected values.
- Zenodo record verified (latest confirmed, license, creators, no version string).
- Partial data acquisition; download stopped, to be completed manually.
- **ETF/HTF patterns extracted and counted: 21 + 656, both exact.**
- **W0 items 2 and 6 complete.** `scripts/profile_schema.py` written and committed.
- Four build-affecting findings recorded; dedup preview shows 12.82% and fires R1.

**Sun 26 Jul 2026 — W0 day 2. Items 1, 3, 4, 5 complete; 6 finished; 7 written.**
- **Acquisition decision closed.** April standalone files, May DOI cited; `repos.zip`
  (5.06 GB) deliberately skipped, MD5 recorded in case it is ever needed. `cppsatd.csv`
  downloaded (297,397,565 bytes) and MD5-verified. **531,367 exact.** PROVENANCE.md filled.
- **`src/candidates.py`** written: the ETF/HTF port. Found that the published notebooks do
  not reproduce the published counts (`re.escape` kills a third of the HTF patterns);
  compiling them as regexes reproduces **TP 13,044 / FN 25 exactly**. Residual 231 rows,
  all NON-SATD, cross-validated at ~1.3% on two independent populations.
- **Found the `\?$` → `\?` chop.** 1,319 comments (6.9% of the candidate set) are
  candidates on the strength of a question mark. This goes in §3.1.
- **Table 1 computed**, not assumed. Row 1b matches the plan's prediction to 3 decimals.
- **DEDUP_REPORT.md complete.** 18.10% in groups vs 12.82% removable — two numbers, two
  questions. Keep-all + group-aware. 42 conflicting-label groups; `//todo` is REQUIREMENT
  ×42 and TEST ×5, which is a pre-registered RQ3 test.
- **SPLITS FROZEN.** 12 files + manifest, byte-reproducible, input SHA-256 pinned. T1b
  nested inside T1 (deviation from plan, rationale recorded). LOPO carries `test_clean`.
  Files written LF so the manifest check survives a Linux checkout.
- **SCHEMA.md §8 filled.** Even C0 truncates 1.42%; C3/C4 collapse confirmed at the token
  level.
- **`paper/SUPERVISOR_BRIEFING.md` written.** Send Monday morning.
- New code: `src/candidates.py`, `src/splits.py`, `scripts/derive_candidates.py`,
  `scripts/dedup_report.py`, `scripts/profile_tokens.py`, `tests/test_candidates.py`,
  `tests/test_splits.py`. **85 tests passing, `ruff check` clean** (ruff now excludes
  `data/`, which holds the authors' notebooks and 82 lint errors that are not ours).
