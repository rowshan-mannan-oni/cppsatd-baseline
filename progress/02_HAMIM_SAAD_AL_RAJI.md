# Progress — Hamim Saad Al Raji (210042143)

**Plan:** [02_HAMIM_SAAD_AL_RAJI.md](../02_HAMIM_SAAD_AL_RAJI.md) · **Updated:** Sat 25 Jul 2026
**Current week:** W0 (Sat 25 Jul – Sun 2 Aug)
**W0 items complete: 1 / 7** (done for you) · **Gates passed: 0 / 7**

> **W0 is your most consequential week even though your results start in W2.** A sloppy
> harness turns W2 into two weeks and slips the whole project into the TechDebt fallback.

---

## Status

Not started by Hamim. **Item 1 has already been done for him** — read that before
starting anything, to avoid building a second repo.

The repository, the §6 layout, and a pinned conda environment all exist and are verified.
Every `src/` and `scripts/` file exists as a **stub carrying its contract in the
docstring** — the interfaces are sketched, none of the behaviour is implemented.

---

## W0 checklist

| # | Item | Status |
|---|---|---|
| 1 | Repo + pinned environment | ✅ **done — do not redo** |
| 2 | `src/registry.py` append-only writer | 🟡 stub + column list; **schema conflict open, see below** |
| 3 | `src/train.py` config-driven entrypoint | 🟡 stub only |
| 4 | `scripts/runner.py` FIFO queue | 🟡 stub only |
| 5 | `src/metrics.py` + unit tests | 🟡 stub only, no tests |
| 6 | Toy end-to-end run → registry row + predictions | ⬜ not started — **this is your G0** |
| 7 | Fixed hyperparameter defaults | 🟡 written into the example config; **needs your sign-off** |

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

### ⚠️ Open decision — registry schema conflict, settle before writing any row

The two plan documents disagree, and this is yours to resolve:

- `00_GLOBAL_PLAN.md` §6 lists **15 columns**.
- `02_HAMIM_SAAD_AL_RAJI.md` W0.2 lists **19** — adding `macro_f1_no_doc`,
  `per_class_p_json`, `per_class_r_json`, and **`predictions_path`**.

**The 19-column version is the correct one**, and the difference is not cosmetic:

- `predictions_path` — McNemar needs paired per-example predictions, and they cannot be
  recovered from an F1 score. Skipping it means re-running ~200 jobs in W6. Your own
  risk list calls this non-negotiable.
- `macro_f1_no_doc` — §3.2 *requires* macro-F1 reported with and without the
  Documentation class. The 15-column schema cannot express it.

`runs/results.csv` currently carries the **15-column** header from §6. It is header-only,
so fixing it now costs nothing and is a migration once rows exist.

---

## Blocked by

| Dependency | Owner | For | Status |
|---|---|---|---|
| `data/SCHEMA.md` field names | Rowshan | building `data.py` / `train.py` | ⬜ pending |
| Frozen splits + `COUNTS.md` | Rowshan | W1 split-integrity assertions | ⬜ pending, needed Sun 2 Aug |
| University GPU server access | — | CUDA check, then W2 | ⬜ unverified |

**You are not idle-blocked.** Your plan says to parameterise the split path and stub it
with random ids until Rowshan's JSON lands. `registry.py`, `metrics.py` + unit tests, and
`runner.py` need no data at all and are most of W0.

## Blocking

| Who | Waiting on | When |
|---|---|---|
| **Mainul** | the harness — his M4 runs get queued in W1 | Mon 3 Aug |
| **Mainul** | G2 handover note on whether M2 or M3 is stronger, so he sweeps the better one first | Sun 16 Aug |
| Everyone | `runner.py` — without the queue, the card idles and people launch jobs by hand | W2 onward |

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
