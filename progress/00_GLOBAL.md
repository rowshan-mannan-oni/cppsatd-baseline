# Global Progress

**Plan:** [00_GLOBAL_PLAN.md](../00_GLOBAL_PLAN.md) · **Updated:** Sun 26 Jul 2026 (evening)
**Target:** SANER 2027 Research Track · abstract **Mon 21 Sep**, paper **Fri 25 Sep 2026**

| Countdown | Days left |
|---|---|
| **G0** — foundation locked | Sun 2 Aug · **7** |
| **G5** — complete draft, the critical gate | Sun 6 Sep · **42** |
| Abstract to EasyChair (missing it forfeits the paper) | Mon 21 Sep · **57** |
| **Paper deadline** | Fri 25 Sep · **61** |

**Overall: W0 day 2 of 9 weeks. Gates passed 0/9. Runs in registry 0 / ~210.**
**G0 items 12/19. Rowshan's half is done bar the supervisor's reply — SPLITS ARE FROZEN,
five days early, and both teammates are unblocked.**

---

## Gates

| Gate | Week | Due | Rowshan | Hamim | Mainul | Verdict |
|---|---|---|---|---|---|---|
| **G0** foundation and lock-down | W0 | Sun 2 Aug | 🟡 **6/7** | 🟡 6/7 | ⬜ 0/5 | 🟡 |
| **G1** baselines B0–B4 | W1 | Sun 9 Aug | ⬜ | ⬜ | ⬜ | ⬜ |
| **G2** RQ1 + RQ2 answered | W2 | Sun 16 Aug | ⬜ | ⬜ | ⬜ | ⬜ |
| **G3** RQ3 answered, incl. directional | W3 | Sun 23 Aug | ⬜ | ⬜ | ⬜ | ⬜ |
| **G4** RQ4 answered · RQ5 go/no-go | W4 | Sun 30 Aug | ⬜ | ⬜ | ⬜ | ⬜ |
| **G5** ⚠️ **complete draft or switch venue** | W5 | Sun 6 Sep | ⬜ | ⬜ | ⬜ | ⬜ |
| **G6** review and revision | W6 | Sun 13 Sep | ⬜ | ⬜ | ⬜ | ⬜ |
| **G7** compliance and polish | W7 | Sun 20 Sep | ⬜ | ⬜ | ⬜ | ⬜ |
| **G8** submitted | W8 | Fri 25 Sep | ⬜ | ⬜ | ⬜ | ⬜ |

> **G5 is a hard switch, not a checkpoint.** No complete draft on Sunday 6 September →
> target moves to TechDebt/MSR (23–26 Oct) **that day**, no debate. Same manuscript
> format, four extra weeks. Rowshan calls it.

---

## Contributions

| | Contribution | Depends on | Status |
|---|---|---|---|
| **C1** | First ML/LLM baseline on CppSATD | RQ1, RQ2 | ⬜ |
| **C2** | The construction-ceiling correction (§3.1) — the paper's methodological spine | Rowshan W0 item 5 | 🟡 **Table 1 computed**; §3.1 prose due W2 |
| **C3** | Directional code context (`preceding` vs `succeeding`) — nobody has measured this | RQ3 | ⬜ |
| **C4** | Rare-class comparison, 6 strategies on a 179:1 skew | RQ4 | ⬜ |
| **C5** | Reproducible artifact | all | 🟡 repo + pinned env + **frozen hash-pinned splits** |
| **C6** | *(stretch)* Java→C++ transfer | RQ5 | ⬜ cut at G4 if C1–C5 not green |

**C1–C5 constitute a complete, submittable paper.**

---

## Model roster (§3.3) — 11 entries, frozen, no additions

| ID | Model | Owner | T1 | T1b | T2 | LOPO |
|---|---|---|---|---|---|---|
| B0 | ETF/HTF keyword patterns | Rowshan | 🟡 detector built in `src/candidates.py`; needs a registry row | 🟡 | ⬜ | ⬜ |
| B1 | MAT tag matching | Rowshan | ⬜ | ⬜ | ⬜ | ⬜ |
| B2 | TF-IDF + LinearSVC | Rowshan | ⬜ | ⬜ | ⬜ | ⬜ |
| B3 | TF-IDF + CHI + XGBoost | Rowshan | ⬜ | ⬜ | ⬜ | ⬜ |
| B4 | CNN over word embeddings | Hamim | ⬜ | ⬜ | ⬜ | ⬜ |
| M1 | BERT-base | Hamim | ⬜ | ⬜ | ⬜ | — |
| M2 | **CodeBERT** *(primary)* | Hamim | ⬜ | ⬜ | ⬜ | ⬜ |
| M3 | **CodeT5-base** *(primary)* | Hamim | ⬜ | ⬜ | ⬜ | ⬜ |
| M4 | Flan-T5-base | Mainul | ⬜ | ⬜ | ⬜ | — |
| M5 | Qwen-Coder 7B + QLoRA *(stretch)* | Mainul | — | ⬜ | ⬜ | — |
| M6 | Qwen-Coder 7B ICL *(stretch)* | Mainul | — | ⬜ | ⬜ | — |

**Experiment matrix:** RQ3 context conditions C0–C4 + C2p/C2s — 0/7 implemented.
RQ4 imbalance strategies I0–I5 — 0/6 implemented.

---

## Shared infrastructure (§6)

| Component | Owner | Status |
|---|---|---|
| Repo + §6 layout | — | ✅ committed on `main` |
| Pinned environment (shared laptop) | Hamim | ✅ conda `cppsatd`, torch 2.6.0+cu126 verified locally · ⚠️ **not verified against the server's CUDA** |
| Pinned environment (Hamim's Mac, dev-only) | Hamim | ✅ separate `cppsatd` env, Apple Silicon, standard torch 2.6.0 wheel, MPS backend confirmed available, `bitsandbytes` skipped (CUDA-only, not needed until W5) |
| `data/splits/` frozen | Rowshan | ✅ **FROZEN 26 Jul** — 12 files + `MANIFEST.json`, byte-reproducible, input SHA-256 pinned, 20 integrity tests |
| `src/candidates.py` (ETF/HTF → T1b membership) | Rowshan | ✅ reproduces TP 13,044 / FN 25 exactly; `data/candidates.csv` is the **only** source of T1b membership — do not re-derive |
| `src/registry.py` | Hamim | ✅ 19-column schema, `append()` implemented, dirty-check scoped to `src/`/`configs/`/`scripts/`, 6 tests passing |
| `src/data.py` (loading + labels) | Rowshan (schema) / Hamim (loading) | 🟡 `load_manual`/`normalise_comment`/label helpers done and tested (27 tests) · context assembly (`assemble()`) delegates to Mainul's `src/context.py`, not yet built |
| `src/train.py` | Hamim | ✅ HF Trainer entrypoint, config→data→metrics→registry wired, 10 tests passing · B4/M1/M2 only, M3/M4 seq2seq deferred to W2 · real runs blocked on frozen splits |
| `scripts/runner.py` + `queue/` | Hamim | ✅ FIFO with `p0_`/`p1_`/`p2_` priority, done/failed handling, 6 tests passing |
| `src/metrics.py` | Hamim | ✅ `classification_report`/`mcnemar`/`bootstrap_macro_f1_ci`, 5 tests against hand-computed toy data |
| `tests/` + pytest config | Hamim + Rowshan | ✅ **85 tests** (registry, metrics, runner, data, train, candidates, splits), `ruff check` clean — ruff now excludes `data/`, which holds the authors' notebooks |
| `scripts/make_tables.py` | Rowshan + Hamim | 🟡 stub (due W4) |
| `runs/results.csv` | Hamim | ✅ 19-column header (schema conflict resolved) · 🟡 **0 rows** — first real row blocked on frozen splits |
| `paper/main.tex` | Rowshan | ⬜ (due W4) |

**The five rules are in force from now:** no number by hand · a run not in the registry
did not happen · `queue/` not calendars · splits frozen at G0 · branch per person, PR to
`main`, one reviewer.

---

## Dataset

| | Status |
|---|---|
| DOI `10.5281/zenodo.15562944` | ✅ **verified latest** (concept 15275192, 3 versions) |
| License CC BY 4.0 | ✅ confirmed on the record |
| Version string | ⚠️ **none set** — recorded as "(none)" |
| Acquisition decision | ✅ **closed 26 Jul** — April standalone files, May DOI cited; May record ships only one 5.11 GB zip, 5.06 GB of which is unused source |
| `manual_annotations.csv` (21.7 MB) | ✅ on disk, **MD5-exact** |
| `cppsatd.csv` (297 MB) | ✅ on disk, **MD5-exact** — **531,367 verified** |
| `Annotation_Reference_Document.pdf` | ✅ on disk, MD5-exact — Mainul's ICL definitions |
| `cppsatd.data.extraction.zip` | ✅ MD5-exact, extracted — **21 ETF + 656 HTF, counts exact** |
| `repos.zip` (5.06 GB) | ⬜ **deliberately skipped** — no task reads it; MD5 recorded |
| Provenance | ✅ [PROVENANCE.md](../cppsatd-baseline/data/raw/PROVENANCE.md) — all checksums, decision rationale |
| Counts reproduced | ✅ [COUNTS.md](../cppsatd-baseline/data/COUNTS.md) — all published counts match |
| Schema documented | ✅ [SCHEMA.md](../cppsatd-baseline/data/SCHEMA.md) — **§8 token distributions filled** |
| Dedup report | ✅ [DEDUP_REPORT.md](../cppsatd-baseline/data/DEDUP_REPORT.md) — **18.10% in groups**, keep-all + group-aware |
| Keyword ceiling / Table 1 | ✅ computed, not assumed — `data/CEILING_STATS.json` |
| Splits frozen | ✅ **FROZEN 26 Jul** |

### Verified dataset facts

35,098 rows · 8,242 / 3,917 / 442 / 422 / 46 · skew **179.2:1** · **13,069** SATD vs
**22,029** NON-SATD · **531,367** mined comments. The **§3.1 ceiling arithmetic closes with
no slack**: 22,029 = FP 5,929 + TN 16,100, and 13,069 = TP 13,044 + FN 25. The
13,044/13,069 gap is exactly the 25 non-candidate SATD, decomposing as 17 Design/Code +
4 Requirement + 4 Defect — a decomposition now **independently reproduced by running the
patterns**, not only by subtraction.

**Table 1, computed 26 Jul.** The keyword detector on the 35,098-row set scores
**P 0.679 · R 0.998 · F1 0.808** (our matcher) or **P 0.688 · R 0.998 · F1 0.814** (the
descriptor's own partition) — the latter matching the plan's predicted 0.687/0.998/0.815.
On T1b, where every row is a keyword match by definition, **recall is exactly 1.000**.

**⚠️ The concrete form of the ceiling argument.** `hard_to_find_features.txt`'s last
pattern is `\?$`, but the authors' loader chops the final character to strip a trailing
comma that line does not have — so it chops the `$`. **1,319 comments, 6.9% of the whole
candidate set, are SATD candidates because they contain a question mark.** For that slice,
"keyword detection" is punctuation matching. This belongs in §3.1.

---

## Risk register — live status

| # | Risk | Status |
|---|---|---|
| R1 | Split leakage from duplicate comments | ✅ **FIRED AND HANDLED** — 18.10% of rows sit in an exact-duplicate group (12.82% removable), and duplication is *worse* inside the SATD class (21.65% vs 15.94%). All splits are group-aware on `normalise_comment`, asserted leak-free by 20 tests. Residual: LOPO cannot be group-aware by definition; 0.6–3.2% per fold, `test_clean` reported as primary. The 13.31% normalised figure recomputed post-fix as **13.32%** — the bug did not move the headline |
| R2 | Scooped | ✅ novelty re-verified 25 Jul; re-check at G7 |
| R3 | §3.1 ceiling diluted into "we beat keywords" | 🟡 live for the whole project; Rowshan has veto |
| R4 | Documentation class scores 0.000 F1 | 🟡 expected; it is a *result*, not a failure |
| R5 | QLoRA 7B eats the schedule | ⬜ trigger Wed 2 Sep |
| R6 | Uneven workload stalls a critical path | 🟡 loads still assumed, **not corrected at a sync yet** |
| R7 | Augmentation gains illusory (label noise) | ⬜ trigger at W3/W4 inspection |
| R8 | Draft slips past G5 | ⬜ trigger Sun 6 Sep |
| R9 | GPU server unavailable | ⚠️ **server access not yet verified by anyone** |
| R10 | Double-anonymity broken | ✅ holding — repo private, nothing public |

---

## Definition of done — 0 / 14

⬜ every reported number in `results.csv`, every table script-generated ·
⬜ 3 seeds mean ± std everywhere ·
⬜ macro-F1 with **and** without Documentation ·
⬜ LOPO reported alongside stratified ·
⬜ §3.1 ceiling in **Study Design**, not only Threats ·
⬜ McNemar (T1/T1b) + bootstrap CIs (T2) ·
⬜ augmentation label-noise rate hand-measured ·
⬜ Threats covering all four Wohlin categories ·
⬜ C++ absence from CodeBERT/CodeT5 pretraining named as a construct threat ·
⬜ Data Availability + anonymous artifact tested logged-out ·
⬜ IEEEtran 10pt conference, no compsoc, ≤10+2 pages ·
⬜ fully anonymised incl. PDF metadata ·
⬜ novelty re-checked within 7 days of submission ·
⬜ every cited paper read by an author, no statistic from a secondary summary

---

## ⚠️ New constraints discovered 25 Jul — these change the design

| # | Finding | Hits | Consequence |
|---|---|---|---|
| A | `comment_id` is **not unique** (2,144 repeats, ids restart per project) | splits, LOPO, Hamim's assertions | row key must be **`(projectname, comment_id)`** or the row index |
| B | **No candidate flag in the CSV** | **T1b**, the paper's *primary* detection result | ✅ **resolved 26 Jul.** Re-derived into `data/candidates.csv`: **19,204** candidates, TP 13,044 / FN 25 **exact**, 231 rows over on the NON-SATD side only. The published notebooks do not reproduce the published counts (`re.escape` kills a third of the HTF patterns); that discrepancy is itself a paper-worthy validation result |
| C | `preceding_code` **48.07% empty** vs `succeeding_code` 9.21%; **35.92%** of `preceding_code` contains its own comment vs 0.35% | **C3, the directional probe** | confounded twice over; assembly must strip the comment and the primary comparison must run on the both-present subset |
| D | **18.10% of rows in an exact-duplicate group** (12.82% removable), worse inside SATD (21.65%) than outside (15.94%) | every number for six weeks | ✅ **handled 26 Jul.** Group-aware splits on `normalise_comment`, keep-all decision, 20 integrity tests. LOPO exempt by definition — `test_clean` reported |
| E | LOPO with `bitcoin` held out has **zero** Documentation test examples (react-native has 1) | LOPO protocol | ✅ **decided before freezing.** `lopo_bitcoin.json` carries an explicit warning that Documentation F1 is *undefined*, not zero. Report macro-F1 over classes present and say so, or use the no-Documentation variant |
| F | `preceding_code` p99 = 43 lines, `succeeding_code` p99 = 29 | **C3 vs C4** | ✅ **confirmed at the token level 26 Jul.** C3 and C4 share a median (126 tokens) and differ only in the tail; truncation 5.63% vs 7.79%. C4 adds context to about the tail 10% of rows |

## ⚠️ New constraints discovered 26 Jul

| # | Finding | Hits | Consequence |
|---|---|---|---|
| G | **1,319 comments (6.9% of the candidate set) are candidates because they contain a `?`** — the authors' loader chops the `$` off the `\?$` pattern | **§3.1, C2** | the ceiling argument stops being abstract. Goes in Study Design, with the example |
| H | **42 duplicate groups carry conflicting labels**, and every one is a contentless marker (`//todo` → REQUIREMENT ×42, TEST ×5) | **RQ3**, Threats → Construct | a *pre-registered* test for whether context helps: 177 rows the comment alone provably cannot resolve. Mainul should evaluate C0 vs context on this subset specifically |
| I | **Even C0 truncates 1.42%** at 512 tokens — 499 comments exceed the budget unaided | every truncation number | a "% truncated" column reading 0.00 anywhere is a bug, not a result |

## Open decisions

Tracked in [README.md](README.md). **Four of five are now closed.**

1. **Registry schema** — ✅ **resolved 26 Jul 2026.** 19 columns
   (`predictions_path` makes W6's McNemar possible; `macro_f1_no_doc` is required by §3.2).
   `src/registry.py` and `runs/results.csv` both updated.
2. **`src/context.py` vs `src/data.py`** for context assembly — ✅ **resolved 26 Jul
   2026.** `src/context.py` (Mainul, per his own W0 plan) owns C1–C4/C2p/C2s.
   `src/data.py`'s `assemble()` is a thin, documented delegating stub so `train.py` has
   a stable import site; it raises `NotImplementedError` naming `src/context.py` until
   that module exists. **Mainul still needs to be told** — his tracker does not cover it.
3. **Dataset acquisition** — ✅ **resolved 26 Jul 2026 (Rowshan).** April standalone
   files, May DOI cited, `repos.zip` skipped. Rationale and the bounded verification gap
   are in [PROVENANCE.md](../cppsatd-baseline/data/raw/PROVENANCE.md) §1.
4. **Do ETF/HTF ship in the extraction zip?** — ✅ **resolved 25 Jul.** Yes, 21 + 656,
   counts exact. No email needed.
5. **University GPU server CUDA version** — ⬜ **still open, and now the only one.**
   Nothing in W0 needed the server, but **R9 says nobody has verified access at all.**
   This is the next real risk: W1 starts Mon 3 Aug and G1 needs real training runs.

### New open decision

6. **T1b split nesting** — decided by Rowshan, recorded for objection at the Sunday sync.
   T1b is the candidate subset of the T1 assignment rather than an independently drawn
   70/15/15, so the T1-vs-T1b gap that §3.1 rests on cannot be attributed to the draw.
   Cost: T1b's realised proportions are near, not exactly, 70/15/15. **Speak now** — a
   changed split needs a new name and re-runs.

---

## Log

**Sat 25 Jul 2026 — W0 day 1**
- Repo initialised on `main`; §6 layout under `cppsatd-baseline/`; conda env `cppsatd`
  created and verified end-to-end (CUDA kernels execute, not just `is_available()`).
- W0 deliverable templates pre-filled with expected values.
- Zenodo record verified: 15562944 confirmed latest of 3 versions, CC BY 4.0, no version
  string. `manual_annotations.csv` on disk byte-exact — the file W0 actually runs on.
- Progress trackers created for all three contributors.

**Sun 26 Jul 2026 — W0 day 2**
- Hamim: resolved both open decisions blocking further `src/` work — the registry
  schema (19 columns) and context-assembly ownership (`src/context.py`, Mainul, vs
  `src/data.py`). See Open Decisions above.
- Hamim: implemented and unit-tested `src/registry.py`, `src/metrics.py`,
  `scripts/runner.py`, `src/data.py` (loading + labels), and `src/train.py`'s
  config-driven entrypoint (B4/M1/M2 only — M3/M4 deferred to W2). 55 tests passing,
  `ruff check` clean. Everything on branch `hamim/w0-harness-offline`, uncommitted.
- Harness proven end-to-end on synthetic data (real CodeBERT tokenizer, real Trainer
  loop, registry-valid output record, paired predictions saved) — but this is **not**
  the literal G0 (500 real examples); that's blocked on the dataset landing.
- **Bug found and fixed:** the reference `normalise_comment` (originally in
  `scripts/profile_schema.py`) left Doxygen markers (`//!`, `/*!`, `//!<`) behind,
  splitting otherwise-identical comments into different dedup groups (risk R1 leakage,
  worst on Godot/Bitcoin). Fixed in `src/data.py`; `profile_schema.py` now imports the
  one shared implementation, matching SCHEMA.md §6's own instruction. **Rowshan needs to
  re-run `profile_schema.py` before freezing splits** — the 13.31% normalised-dup number
  in SCHEMA.md predates the fix; see the Risk register R1 note above.
- All of this ran on Hamim's personal Mac (Apple Silicon, no CUDA/GPU) against
  synthetic/hand-computed data only — no GPU server access and no real dataset were used
  or needed for any of it.
- **Actual next blocker:** Rowshan's frozen splits (`data/splits/`). Nothing on Hamim's
  side moves to a real run without them.

**Sun 26 Jul 2026 — W0 day 2, evening. Rowshan: items 1, 3, 4, 5 complete; 6 finished;
7 written. SPLITS FROZEN, five days early.**
- **Dataset fully acquired and pinned.** `cppsatd.csv` downloaded (297,397,565 bytes),
  **531,367 rows verified exact**. All four files MD5-exact against the Zenodo manifest.
  Acquisition decision closed: April standalone files, May DOI cited, `repos.zip`
  (5.06 GB) deliberately skipped because nothing reads it. PROVENANCE.md complete,
  including the one bounded gap (the 5.1 GB bundle was not unzipped; identity rests on
  cross-record MD5 equality).
- **The candidate flag is re-derived** (`src/candidates.py`, `data/candidates.csv`). The
  published notebooks **do not** reproduce the published counts — `re.escape` in
  `htf_extraction_pipeline` cell 9 makes a third of the 656 HTF patterns literal strings.
  Compiling them as regexes gives **TP 13,044 and FN 25, both exact**. Residual 231 rows,
  all NON-SATD, cross-validated at ~1.3% on two independent populations. **T1b is ours,
  stated as such; Table 1's TP/FN column is theirs.**
- **The 25 non-candidate SATD decompose as 17/4/4 by pattern matching** — independently
  reproducing what COUNTS.md §2 got by subtraction. Two routes, same five numbers.
- **Found the `\?$` → `\?` chop**: 1,319 comments (6.9% of the candidate set) are
  candidates because they contain a question mark. Finding G above; it makes §3.1
  concrete.
- **Table 1 computed, not assumed.** Row 1b (P 0.688 / R 0.998 / F1 0.814) matches the
  plan's prediction to three decimals. On T1b recall is exactly 1.000.
- **DEDUP_REPORT.md complete.** 18.10% of rows in exact-duplicate groups vs 12.82%
  removable — two numbers for two questions, and earlier notes quoted the second while
  arguing the first. Keep-all + group-aware. 42 conflicting-label groups → finding H.
- **SPLITS FROZEN.** 12 files + `MANIFEST.json`, byte-reproducible under `--force`, input
  SHA-256 pinned, 20 integrity tests. T1b nested inside T1 (open decision 6). Every T2
  fold has 2–7 Documentation examples. LOPO carries `test_clean`. Files are written LF so
  the manifest check survives a checkout on the Linux server.
- **SCHEMA.md §8 filled**, five days before Mainul's Fri 31 Jul ask. C3/C4 collapse
  confirmed at the token level; C0 truncates 1.42% (finding I).
- **`paper/SUPERVISOR_BRIEFING.md` written** — send Monday morning 27 Jul.
- 85 tests passing, `ruff check` clean. New: `src/candidates.py`, `src/splits.py`,
  `scripts/derive_candidates.py`, `scripts/dedup_report.py`, `scripts/profile_tokens.py`,
  `tests/test_candidates.py`, `tests/test_splits.py`.
- **Next real risk is R9.** No W0 task needed the GPU server, so nobody has yet verified
  it exists, has space, or matches the pinned CUDA. W1 starts Mon 3 Aug and G1 needs real
  runs. **Raise it first at the Sunday sync.**
