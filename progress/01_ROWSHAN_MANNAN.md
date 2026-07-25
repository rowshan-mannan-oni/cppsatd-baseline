# Progress — Rowshan Mannan (210042145)

**Plan:** [01_ROWSHAN_MANNAN.md](../01_ROWSHAN_MANNAN.md) · **Updated:** Sat 25 Jul 2026
**Current week:** W0 (Sat 25 Jul – Sun 2 Aug) · **Personal target:** Fri 31 Jul, not Sunday
**W0 items complete: 2 / 7** (2 partial) · **Gates passed: 0 / 9**

> **You are the critical path this week.** Both teammates are blocked on your outputs.
> See "Blocking" below before deciding what to do next.

---

## Status

Day 1 of 9. Infrastructure is up; the data work has not started.

Repository and conda environment exist and are verified (this was formally Hamim's W0
item 1 — **tell him, or he will build a second one**; §8 marks the harness as
single-owner, must-not-be-built-twice). The Zenodo record has been resolved and pinned
down, but the dataset is not fully on disk yet.

---

## W0 checklist

| # | Item | Deliverable | Status |
|---|---|---|---|
| 1 | Acquire and pin | `data/raw/PROVENANCE.md` | 🟡 **partial** — see below |
| 2 | Reproduce published counts | `data/COUNTS.md` | ✅ **done** — all checkable counts reproduce; 13,044/13,069 resolved |
| 3 | Deduplication analysis | `data/DEDUP_REPORT.md` | 🟡 preview only: **12.82% exact dups → R1 fires** |
| 4 | Build and freeze splits | `data/splits/*.json` | ⬜ not started (`splits.py` is a stub) |
| 5 | Keyword ceiling (§3.1) | Table 1 confusion matrices | 🟡 **arithmetic confirmed**, patterns in hand; B0 run outstanding |
| 6 | Schema documentation | `data/SCHEMA.md` | ✅ **done** except token distributions (§8, needs tokenizer) |
| 7 | Supervisor briefing | venue sign-off | ⬜ not started |

### What items 2 and 6 established

Run `python scripts/profile_schema.py` to regenerate any of this.

- **35,098 rows exact.** Per-class 8,242 / 3,917 / 442 / 422 / 46. Skew **179.2:1** ✅
- **13,044 vs 13,069 resolved.** The delta is exactly the 25 SATD found among
  non-candidates, decomposing as **17 Design/Code + 4 Requirement + 4 Defect, and zero
  Test/Documentation** — a decomposition not in the descriptor and worth a sentence.
- **§3.1 ceiling arithmetic closes with no slack.** Observed NON-SATD = 22,029 = predicted
  FP 5,929 + TN 16,100. Observed SATD = 13,069 = TP 13,044 + FN 25. The ceiling argument
  is sound before a single pattern has been run.
- **ETF/HTF patterns located** in `cppsatd.data.extraction.zip`: **21 ETF and 656 HTF,
  both exact.** No email to the authors needed.

### ⚠️ Four findings that change how the team builds

1. **`comment_id` is not unique** — 2,144 repeats; ids restart per project. The row key is
   **`(projectname, comment_id)`**. Splits keyed on `comment_id` alone would silently merge
   unrelated comments across projects.
2. **No candidate flag ships in the CSV.** T1b's 18,973 must be **re-derived** by running
   ETF/HTF. B0 moves onto T1b's critical path, and reproducing 18,973 is itself a
   validation result for the paper.
3. **`preceding_code` is empty 48.07% vs `succeeding_code` 9.21%**, and **35.92% of
   `preceding_code` contains its own comment** vs 0.35%. Mainul's C3 is confounded twice
   over unless assembly strips the comment and compares on the both-present subset.
4. **12.82% exact duplicate comments** — over threshold, **splits must be dedup-aware**.

Plus: **LOPO with `bitcoin` held out has zero Documentation test examples** (react-native
has 1). Macro-F1 there is a 4-class average unless handled explicitly — decide before
freezing splits.

### Item 1 detail — what is actually pinned

Verified against the Zenodo API on 25 Jul 2026:

- ✅ **`10.5281/zenodo.15562944` confirmed to be the latest version.** Concept
  `15275192` has three versions: 15275193 (24 Apr) → 15284981 (26 Apr) → **15562944
  (31 May)**. The `versions/latest` pointer resolves to 15562944.
- ✅ License confirmed **CC BY 4.0** on the record itself.
- ✅ Creators for the citation: Pham, Phuoc · Sridharan, Murali · Esposito, Matteo ·
  Lenarduzzi, Valentina.
- ⚠️ **The record has no version string set.** Record `(none)` in PROVENANCE.md rather
  than leaving a blank that reads as unfilled.
- ⬜ `PROVENANCE.md` still a template — checksums and download date not recorded.

**Files on disk** (`cppsatd-baseline/data/raw/`, gitignored), byte-exact against the
Zenodo manifest:

| File | Bytes | Status |
|---|---|---|
| `manual_annotations.csv` | 21,703,040 | ✅ complete — **this is the file W0 runs on** |
| `Annotation_Reference_Document.pdf` | 195,094 | ✅ complete — Mainul needs it in W1 |
| `cppsatd.data.extraction.zip` | 11,165 | ✅ complete — **check for ETF/HTF patterns** |
| `cppsatd.csv` | — | ⬜ absent (297 MB) — needed only for the 531,367 count |
| `Replication_package.zip` | — | ⬜ absent (5.1 GB canonical bundle) |

**Acquisition decision still open (yours to make).** The canonical May record is one
5.1 GB zip, but 5.06 GB of it is `repos.zip` — raw C++ source that no W0 task needs,
since `preceding_code`/`succeeding_code` ship inside the CSV. The real data is ~319 MB
and the superseded April record exposes it as standalone files. Either pull the 5.1 GB
bundle, or pull April's standalone files and checksum-verify them against the bundle
later. The second gets you working sooner but pins a superseded DOI until verified.

---

## Blocked by

**Nobody on the team.** Every W0 item is pure data work you can do alone.

External only:

| Dependency | For | Note |
|---|---|---|
| `cppsatd.csv` (297 MB) | the 531,367 count only | you are handling this yourself; **nothing else needs it** |
| CodeBERT tokenizer (~2 MB) | `SCHEMA.md` §8 token distributions | small HF fetch, not yet done |
| Supervisor's calendar | item 7 | **send the one-pager early** — the reply takes days, the writing takes 20 min |
| ~~ETF/HTF patterns~~ | ~~item 5, B0~~ | ✅ **resolved** — 21 ETF + 656 HTF found in `cppsatd.data.extraction.zip`, counts exact |

---

## Blocking

| Who | Waiting on | Needed by |
|---|---|---|
| **Hamim** | `SCHEMA.md` field names — he builds `data.py`/`train.py` against them | ASAP; stubbing with random ids until then |
| **Hamim** | frozen splits + `COUNTS.md` — his W1 split-integrity assertions check distributions against your counts | Sun 2 Aug (his W1 starts Mon 3rd) |
| **Mainul** | `SCHEMA.md` **token-length distributions** for both code fields | **Fri 31 Jul** — he asks explicitly |

✅ **Hamim is unblocked** — field names, literal label strings, literal project strings,
empty rates, and the composite-key warning are all in `SCHEMA.md`. **Send it now.**

🟡 **Mainul is mostly unblocked** — he has line-level distributions, the 48%/9% availability
asymmetry, and the containment leakage. Only the *token* counts (§8) are outstanding, and
the line data already answers his C3-vs-C4 question: **p99 is 43 lines preceding and 29
succeeding, so C3 (±16) already captures ≥ p90 of both fields and C3/C4 will be nearly
identical for most rows.** That is the collapse his risk list predicted. **Send it today** —
it changes his W0 design work, and the news about `preceding_code` is bad enough that he
needs the whole week to react.

**Remaining order:** DEDUP (full) → splits → B0/keyword ceiling. Strictly sequential.
PROVENANCE and the supervisor briefing are independent and can slot in anywhere.

**If you overrun:** hand dedup to Mainul, keep the splits. Splits are not transferable (§8).

---

## Gates

| Gate | Due | Status |
|---|---|---|
| G0 — dataset owned, splits frozen, ceiling computed, supervisor signed off | Sun 2 Aug | ⬜ |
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
- W0 deliverable templates pre-filled with expected values: `COUNTS.md`,
  `DEDUP_REPORT.md`, `SCHEMA.md`, `PROVENANCE.md`.
- Zenodo record verified (latest confirmed, license, creators, no version string).
- Partial data acquisition; download stopped, to be completed manually.
- **ETF/HTF patterns extracted and counted: 21 + 656, both exact.** Open decision closed.
- **W0 items 2 and 6 complete.** `scripts/profile_schema.py` written and committed;
  `COUNTS.md` and `SCHEMA.md` filled with verified numbers; `SCHEMA_STATS.json` emitted.
- Four build-affecting findings recorded above; dedup preview shows 12.82% and fires R1.
