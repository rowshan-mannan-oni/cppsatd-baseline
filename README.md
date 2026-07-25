# SATD in C++ — SANER 2027 Submission

Research repository for *Establishing the First ML and LLM Baseline for Self-Admitted
Technical Debt Detection and Classification in C++*.

**Target:** SANER 2027 Research Track — abstract Mon 21 Sep 2026, paper **Fri 25 Sep 2026**.
**Dataset:** CppSATD, `10.5281/zenodo.15562944` (CC BY 4.0).

> **Double-anonymous venue.** This repository stays private until SANER notification
> (1 Dec 2026). No arXiv preprint, no public GitHub, no posting the title. The
> review-time artifact goes to anonymous.4open.science; the named Zenodo release
> happens only after acceptance. See `00_GLOBAL_PLAN.md` §1 and risk R10.

## Layout

| Path | Contents |
|---|---|
| `00_GLOBAL_PLAN.md` | The plan of record. Read first. |
| `01_…`, `02_…`, `03_…` | Per-person plans (Rowshan, Hamim, Mainul). |
| `paper_division.md`, `Planning.md` | Reading assignment and earlier planning notes. |
| `Summary/` | Per-paper reading summaries — **gitignored** (local working notes). |
| `Papers/` | Reference PDFs — **gitignored** (publisher copyright). |
| `cppsatd-baseline/` | The code artifact. Layout fixed by `00_GLOBAL_PLAN.md` §6. |

`cppsatd-baseline/` is a self-contained subtree on purpose: it is what ships to
anonymous.4open.science and Zenodo, with none of the planning docs above it.

## Environment

```powershell
conda env create -f environment.yml
conda activate cppsatd
python -c "import torch; print(torch.__version__, torch.cuda.is_available())"
```

Pinned versions live in `environment.yml`. Regenerate the exact lock with
`conda env export --no-builds > environment.lock.yml` before the artifact release.

**Compute note.** The plan assumes a 24 GB card. The M5/M6 Qwen-Coder 7B QLoRA and
ICL runs need it; the encoder models B4/M1–M4 fit an 8 GB laptop card at batch 8 with
gradient accumulation (risk R9's fallback path).

## The five infrastructure rules (`00_GLOBAL_PLAN.md` §6)

1. **No number reaches the paper by hand.** Everything in `paper/tables/` is emitted by
   `scripts/make_tables.py` from `runs/results.csv`.
2. **A run that is not in the registry did not happen.** Append to `runs/results.csv`
   via `src/registry.py`, never by editing the CSV.
3. **`queue/`, not calendars.** Drop a config in `queue/`; `scripts/runner.py` executes
   FIFO. Prefix `p0_`/`p1_`/`p2_` for priority.
4. **Splits are frozen at G0 and never regenerated.** A changed split gets a new name and
   every affected run is re-executed.
5. **Branch per person, PR to `main`, one reviewer.** No direct pushes to `main`.
