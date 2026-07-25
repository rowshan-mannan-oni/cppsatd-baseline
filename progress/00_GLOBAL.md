# Global Progress

**Plan:** [00_GLOBAL_PLAN.md](../00_GLOBAL_PLAN.md) · **Updated:** Sat 25 Jul 2026
**Target:** SANER 2027 Research Track · abstract **Mon 21 Sep**, paper **Fri 25 Sep 2026**

| Countdown | Days left |
|---|---|
| **G0** — foundation locked | Sun 2 Aug · **8** |
| **G5** — complete draft, the critical gate | Sun 6 Sep · **43** |
| Abstract to EasyChair (missing it forfeits the paper) | Mon 21 Sep · **58** |
| **Paper deadline** | Fri 25 Sep · **62** |

**Overall: W0 day 1 of 9 weeks. Gates passed 0/9. Runs in registry 0 / ~210.**

---

## Gates

| Gate | Week | Due | Rowshan | Hamim | Mainul | Verdict |
|---|---|---|---|---|---|---|
| **G0** foundation and lock-down | W0 | Sun 2 Aug | ⬜ 0/7 | ⬜ 1/7 | ⬜ 0/5 | ⬜ |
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
| **C2** | The construction-ceiling correction (§3.1) — the paper's methodological spine | Rowshan W0 item 5 | ⬜ |
| **C3** | Directional code context (`preceding` vs `succeeding`) — nobody has measured this | RQ3 | ⬜ |
| **C4** | Rare-class comparison, 6 strategies on a 179:1 skew | RQ4 | ⬜ |
| **C5** | Reproducible artifact | all | 🟡 repo + pinned env exist |
| **C6** | *(stretch)* Java→C++ transfer | RQ5 | ⬜ cut at G4 if C1–C5 not green |

**C1–C5 constitute a complete, submittable paper.**

---

## Model roster (§3.3) — 11 entries, frozen, no additions

| ID | Model | Owner | T1 | T1b | T2 | LOPO |
|---|---|---|---|---|---|---|
| B0 | ETF/HTF keyword patterns | Rowshan | ⬜ | ⬜ | ⬜ | ⬜ |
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
| Pinned environment | Hamim | ✅ conda `cppsatd`, torch 2.6.0+cu126 verified locally · ⚠️ **not verified against the server's CUDA** |
| `data/splits/` frozen | Rowshan | ⬜ |
| `src/registry.py` | Hamim | 🟡 stub · ⚠️ schema conflict open |
| `src/train.py` | Hamim | 🟡 stub |
| `scripts/runner.py` + `queue/` | Hamim | 🟡 stub |
| `src/metrics.py` | Hamim | 🟡 stub, no unit tests |
| `scripts/make_tables.py` | Rowshan + Hamim | 🟡 stub (due W4) |
| `runs/results.csv` | Hamim | 🟡 header only, **0 rows** |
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
| Version string | ⚠️ **none set** — record as "(none)" |
| `manual_annotations.csv` (21.7 MB) | ✅ on disk, byte-exact |
| `Annotation_Reference_Document.pdf` | ✅ on disk — Mainul's ICL definitions |
| `cppsatd.data.extraction.zip` | ✅ on disk — **check for ETF/HTF patterns** |
| `cppsatd.csv` (297 MB) | ⬜ needed only for the 531,367 count |
| `repos.zip` (5.06 GB) | ⬜ **no W0 task needs it** |
| Counts reproduced | ⬜ |
| Dedup report | ⬜ |

---

## Risk register — live status

| # | Risk | Status |
|---|---|---|
| R1 | Split leakage from duplicate comments | 🟡 **live** — unmeasured until DEDUP_REPORT exists |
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

## Open decisions

Tracked in [README.md](README.md). Two should be settled **before anyone writes real code**:

1. **Registry schema** — §6's 15 columns vs Hamim's 19. The 19 are correct
   (`predictions_path` makes W6's McNemar possible; `macro_f1_no_doc` is required by §3.2).
   `results.csv` currently has the wrong header, and it is free to fix while empty.
2. **`src/context.py` vs `src/data.py`** for context assembly — Mainul's plan says
   `context.py`, the scaffold says `data.py`. Settle it or they edit one file all of W3.

---

## Log

**Sat 25 Jul 2026 — W0 day 1**
- Repo initialised on `main`; §6 layout under `cppsatd-baseline/`; conda env `cppsatd`
  created and verified end-to-end (CUDA kernels execute, not just `is_available()`).
- W0 deliverable templates pre-filled with expected values.
- Zenodo record verified: 15562944 confirmed latest of 3 versions, CC BY 4.0, no version
  string. `manual_annotations.csv` on disk byte-exact — the file W0 actually runs on.
- Progress trackers created for all three contributors.
