# Progress — Hamim Saad Al Raji (210042143)

**Plan:** [02_HAMIM_SAAD_AL_RAJI.md](../02_HAMIM_SAAD_AL_RAJI.md) · **Updated:** Sun 26 Jul 2026
**Current week:** W0 (Sat 25 Jul – Sun 2 Aug)
**W0 items complete: 6 / 7** (item 6's real-data run still blocked) · **Gates passed: 0 / 7**

> **W0 is your most consequential week even though your results start in W2.** A sloppy
> harness turns W2 into two weeks and slips the whole project into the TechDebt fallback.

---

## Status

Items 2, 4, 5, and 7 are implemented and tested — not stubs anymore. Item 3
(`src/train.py`) is implemented for the encoder-classification path (B4/M1/M2); M3/M4
are deliberately deferred (see log). Item 6, the literal G0 toy run, is proven
end-to-end on synthetic data but not yet run on the real 500 examples — that's blocked
on the dataset landing locally.

55 unit tests passing, `ruff check` clean. All of it developed on a personal Mac laptop
(Apple Silicon, no CUDA/GPU) against synthetic/hand-computed data — no GPU or real
dataset used anywhere. Work sits on branch `hamim/w0-harness-offline`, uncommitted —
pending review and commit messages.

---

## W0 checklist

| # | Item | Status |
|---|---|---|
| 1 | Repo + pinned environment | ✅ **done — do not redo** |
| 2 | `src/registry.py` append-only writer | ✅ 19-column schema, `append()` implemented, dirty-check scoped to `src/`/`configs/`/`scripts/`, 6 unit tests passing |
| 3 | `src/train.py` config-driven entrypoint | ✅ HF Trainer, config → data → metrics → registry wired, 10 tests passing (B4/M1/M2 only — M3/M4 seq2seq deferred to W2, see log) |
| 4 | `scripts/runner.py` FIFO queue | ✅ `p0_`/`p1_`/`p2_` priority, done/failed handling that never crashes the loop, 6 unit tests passing |
| 5 | `src/metrics.py` + unit tests | ✅ `classification_report`, `mcnemar`, `bootstrap_macro_f1_ci`, 5 tests against hand-computed toy data |
| 6 | Toy end-to-end run → registry row + predictions | 🟡 harness proven end-to-end (real CodeBERT tokenizer + Trainer + registry append) on synthetic data — **the literal 500-real-example G0 run is still blocked on the dataset** |
| 7 | Fixed hyperparameter defaults | ✅ reviewed and signed off; `fp16` confirmed CUDA-only, `train.py` ignores it gracefully off-CUDA |

### Item 1 detail — what already exists

- Repo on `main`, §6 layout under `cppsatd-baseline/`.
- Conda env **`cppsatd`**, verified working: Python 3.11.15, **torch 2.6.0+cu126**
  (CUDA kernels execute, not just `is_available()`), transformers 4.48.0, peft 0.14.0,
  bitsandbytes 0.45.0, xgboost 2.1.3, sklearn 1.5.2, statsmodels, imbalanced-learn.
  Pins live in [`environment.yml`](../environment.yml).
- `runs/results.csv` created with a header. `queue/`, `runs/logs/`, `paper/tables/` exist.
- `configs/EXAMPLE_m2_t1b_c0_s42.yaml` encodes your item-7 defaults: AdamW, LR 2e-5,
  batch 16, 5 epochs, 10% linear warmup, max_len 512, early stopping on val macro-F1.

⚠️ **Your risk-list item "CUDA/torch mismatch on the shared server" is NOT closed.**
The env was verified against a local RTX 4070 laptop card. **Check the university
server's CUDA version and re-pin torch to match before W2** — that is the classic
two-day loss.

### ✅ Registry schema conflict — resolved 26 Jul 2026

Went with the 19-column version, as this file recommended. `src/registry.py`'s
`COLUMNS` and `runs/results.csv`'s header both carry it now:
`run_id, timestamp, task, model, context, imbalance, split, seed, macro_f1,
macro_f1_no_doc, per_class_f1_json, per_class_p_json, per_class_r_json, mcc, accuracy,
config_hash, git_sha, wall_clock_s, predictions_path`.

`append()` auto-fills `timestamp`/`git_sha` and refuses to write if `src/`, `configs/`,
or `scripts/` have uncommitted changes — scoped, not the whole repo, since progress
trackers and paper prose churn constantly and shouldn't block an append.

---

## Blocked by

| Dependency | Owner | For | Status |
|---|---|---|---|
| `data/SCHEMA.md` field names | Rowshan | building `data.py` / `train.py` | ✅ done — this tracker had it marked pending in error; SCHEMA.md was already fully written and is what `src/data.py` was built against |
| Frozen splits + `COUNTS.md` | Rowshan | W1 split-integrity assertions, and the real G0 run | ⬜ pending, needed Sun 2 Aug — **this is the actual next blocker, see log** |
| University GPU server access | — | CUDA check, then W2 | ⬜ unverified — still open, nobody's done this |

**You are not idle-blocked.** Your plan says to parameterise the split path and stub it
with random ids until Rowshan's JSON lands. `registry.py`, `metrics.py` + unit tests, and
`runner.py` need no data at all and are most of W0.

## Blocking

| Who | Waiting on | When |
|---|---|---|
| **Rowshan** | re-running `profile_schema.py` (fixed `normalise_comment`, see log) before freezing splits — the 13.31% normalised-dup number in SCHEMA.md was computed with the buggy version | before he freezes splits |
| **Mainul** | the harness — his M4 runs get queued in W1 | Mon 3 Aug |
| **Mainul** | G2 handover note on whether M2 or M3 is stronger, so he sweeps the better one first | Sun 16 Aug |
| **Mainul** | `assemble()` in `src/data.py` delegates to his `src/context.py` — see log for the exact interface contract it expects | before C1–C4/C2p/C2s can run |
| Everyone | `runner.py` — without the queue, the card idles and people launch jobs by hand | W2 onward (now implemented, ready) |

---

## Gates

| Gate | Due | Status |
|---|---|---|
| G0 — registry saving predictions, train/runner/metrics working, toy run end-to-end | Sun 2 Aug | ⬜ |
| G1 — B4 CNN in registry all tasks; split-integrity assertions live in `data.py` | Sun 9 Aug | ⬜ |
| G2 — **RQ1 + RQ2 answered**; M1/M2/M3 all tasks, 3 seeds, LOPO; handover note | Sun 16 Aug | ⬜ |
| G3 — `imbalance.py` complete + tested; augmented data generated; noise rate measured | Sun 23 Aug | ⬜ |
| G4 — **RQ4 answered**; predictions file written *before* results; `make_tables.py` | Sun 30 Aug | ⬜ |
| G5 — statistical tests in tables; RQ5 done or cut; sections to Rowshan **Wed 2 Sep** | Sun 6 Sep | ⬜ |
| G6 — 3 random numbers reproduced from clean checkout; every cell traceable to a `run_id` | Sun 13 Sep | ⬜ |

---

## Log

**Sat 25 Jul 2026**
- Repo, §6 layout, and conda env created and verified (your W0 item 1, done ahead of you).
- `src/` and `scripts/` stubs created, each naming owner, week, and contract.
- `runs/results.csv` seeded with the §6 15-column header — **pending your decision above**.
- Hyperparameter defaults captured in the example config, awaiting your sign-off.

**Sun 26 Jul 2026**
- Resolved the registry schema decision: 19 columns (adds `macro_f1_no_doc`,
  `per_class_p_json`, `per_class_r_json`, `predictions_path`). `src/registry.py` and
  `runs/results.csv`'s header both updated.
- Resolved the context-assembly open decision: `src/context.py` (Mainul, per his own W0
  plan) owns C1–C4/C2p/C2s. `src/data.py::assemble()` is a thin, documented delegating
  stub so `train.py` has a stable import site; it raises `NotImplementedError` naming
  `src/context.py` until that module exists, and `model_input()` short-circuits C0 so
  the harness runs today without waiting on it.
- Implemented `src/registry.py::append()` — dirty-tree check scoped to
  `src/`/`configs/`/`scripts/` (not the whole repo), `git_sha`/`timestamp` auto-fill,
  `config_hash`. 6 unit tests, all passing.
- Implemented `src/metrics.py` — `classification_report` (its `exclude_documentation`
  flag does full-sample filtering; the always-present `macro_f1_no_doc` field only drops
  Documentation's own score from the average — deliberately different numbers, both
  needed by §3.2), `mcnemar`, `bootstrap_macro_f1_ci`. 5 unit tests against
  hand-computed toy data, all passing.
- Implemented `scripts/runner.py` — FIFO queue, `p0_`/`p1_`/`p2_` priority, done/failed
  handling that never crashes the loop. Takes a pluggable executor so it doesn't depend
  on `train.py` existing. 6 unit tests, all passing.
- Implemented `src/data.py` — `load_manual` (schema + `(projectname, comment_id)` row-key
  validation), `normalise_comment`, label helpers (`binary_label`, `five_class_label`,
  `label_slug` — `DESIGN/CODE` → `design_code`). 27 unit tests, all passing.
- **Found and fixed a real bug:** the reference `normalise_comment` (in
  `scripts/profile_schema.py`) left Doxygen markers (`//!`, `/*!`, `//!<`) behind —
  `//! TODO` normalised to `! todo` instead of `todo`, splitting otherwise-identical
  comments into different dedup groups (a risk-R1 leakage path, worst on Godot/Bitcoin,
  both heavy Doxygen users). Fixed in `src/data.py`; `profile_schema.py` now imports the
  one shared implementation per SCHEMA.md §6. **Rowshan needs to re-run
  `profile_schema.py` on the real data before freezing splits** — the 13.31%
  normalised-dup number in SCHEMA.md predates this fix.
- Implemented `src/train.py` — config-driven HF Trainer entrypoint, wired
  data → metrics → registry. Model-adapter seam: B4/M1/M2 registered
  (encoder-classification); M3/M4 raise a clear `NotImplementedError` (seq2seq handling
  deferred to W2, coordinate with Mainul on Sheikhaei protocol fidelity). Saves paired
  per-example predictions to `predictions.jsonl` for W6's McNemar test. 10 unit tests.
- End-to-end smoke test: real `microsoft/codebert-base` tokenizer + a small
  randomly-initialised model of the same architecture, run through the full Trainer
  loop on synthetic rows, producing a registry-schema-valid record and paired
  predictions on disk. This proves the harness plumbing; it is **not** the literal G0
  (500 real examples) — that's still blocked on the dataset landing.
- Reviewed and signed off the hyperparameter defaults in
  `configs/EXAMPLE_m2_t1b_c0_s42.yaml` (item 7); noted `fp16` is CUDA-only and
  `train.py` now ignores it gracefully on non-CUDA boxes.
- Created a second local dev environment: conda env `cppsatd` on my own Mac (Apple
  Silicon, no CUDA) — standard torch 2.6.0 wheel with MPS backend confirmed available,
  `bitsandbytes` skipped (CUDA-only, not needed until M5/QLoRA in W5). Full DL stack
  installed for parity with the shared environment.yml. University GPU server's CUDA
  version is still unverified — separate machine, separate check, still open.
- All of this used synthetic/hand-computed data only, on a machine with no GPU — no
  real CppSATD rows and no GPU server were touched or needed.
- 55 tests passing, `ruff check` clean. Everything on branch
  `hamim/w0-harness-offline`, uncommitted — pending my review and my own commit
  messages, not committed on my behalf.
- **Actual next blocker:** Rowshan's frozen splits (`data/splits/`). Nothing on my side
  moves to a real run without them.
