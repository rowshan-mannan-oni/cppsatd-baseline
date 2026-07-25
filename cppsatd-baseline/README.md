# cppsatd-baseline

Code and artifact for the CppSATD detection/classification study. Layout is fixed by
`00_GLOBAL_PLAN.md` §6 — do not reorganise it mid-project.

## Setup

```powershell
conda env create -f ../environment.yml   # once
conda activate cppsatd
```

## Data

Not vendored. Download CppSATD from `10.5281/zenodo.15562944` into `data/raw/` and
record version string + checksums in `data/raw/PROVENANCE.md`.

`data/splits/` is **committed** and frozen at G0 (rule 4).

## Running an experiment

An experiment is one YAML in `configs/`. To execute it, drop a copy in `queue/`:

```powershell
copy configs\m2_t1b_c0_s42.yaml queue\p1_m2_t1b_c0_s42.yaml
python scripts\runner.py            # FIFO, appends to runs/results.csv
```

Never book GPU time on a calendar (rule 3). Never hand-edit `runs/results.csv` (rule 2).

## Tasks

| ID | Task | Split |
|---|---|---|
| T1 | full-set detection, 35,098 rows | stratified 70/15/15 |
| T1b | candidate-set discrimination, 18,973 rows — **primary detection result** | stratified 70/15/15 |
| T2 | five-class classification, 13,044 rows | stratified 10-fold CV |
| — | secondary, all tasks | leave-one-project-out ×5 |

Seeds `{13, 42, 1337}` on every reported configuration; report mean ± std.

## Module ownership

| File | Owner | Week |
|---|---|---|
| `src/splits.py` | Rowshan | W0 — run once, then never again |
| `src/data.py` | Rowshan / Hamim | W0 |
| `src/baselines.py` | Rowshan | W1 (B0–B3) |
| `src/registry.py`, `src/metrics.py`, `src/train.py` | Hamim | W0 |
| `src/imbalance.py` | Hamim | W4 (I1–I5) |
| `src/train_qlora.py`, `src/icl.py` | Mainul | W5 (M5, M6) |
| `scripts/runner.py` | Hamim | W0 |
| `scripts/make_tables.py` | Rowshan + Hamim | W4 |
