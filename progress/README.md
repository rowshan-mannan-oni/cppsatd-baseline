# Progress Trackers

One file per contributor, tracking real state against the plan of the same name in the
repo root. These are the input to the **Sunday 20:00 sync** — agenda item (i), "gate
passed y/n", should be answerable by reading these three files.

| Tracker | Plan |
|---|---|
| [01_ROWSHAN_MANNAN.md](01_ROWSHAN_MANNAN.md) | [../01_ROWSHAN_MANNAN.md](../01_ROWSHAN_MANNAN.md) |
| [02_HAMIM_SAAD_AL_RAJI.md](02_HAMIM_SAAD_AL_RAJI.md) | [../02_HAMIM_SAAD_AL_RAJI.md](../02_HAMIM_SAAD_AL_RAJI.md) |
| [03_MD_MAINUL_HASAN.md](03_MD_MAINUL_HASAN.md) | [../03_MD_MAINUL_HASAN.md](../03_MD_MAINUL_HASAN.md) |

## Conventions

- ✅ done · 🟡 partial · ⬜ not started · ⚠️ needs a decision or carries a warning
- **Update before the Sunday sync**, not after. A tracker that lags is worse than none,
  because people plan against it.
- Every entry says what *exists on disk*, not what is intended. "Stub written" is 🟡,
  never ✅.
- A gate is **binary**. No gate is passed "mostly" (`00_GLOBAL_PLAN.md` §5).
- Keep the **Blocked by** / **Blocking** tables current. They are the point of the whole
  exercise: three people sharing one GPU and one codebase, where the usual failure is
  someone sitting blocked without saying so.
- Append to **Log** with a dated bullet; do not rewrite history.

## Open decisions carried in these files

| # | Decision | Owner | In |
|---|---|---|---|
| 1 | Registry schema: §6's 15 columns vs the 19 in Hamim's plan (`predictions_path`, `macro_f1_no_doc`) | Hamim | [02](02_HAMIM_SAAD_AL_RAJI.md) |
| 2 | Context assembly lives in `src/context.py` or `src/data.py` | Mainul + Hamim | [03](03_MD_MAINUL_HASAN.md) |
| 3 | Dataset acquisition: canonical 5.1 GB bundle vs April standalone files + verification | Rowshan | [01](01_ROWSHAN_MANNAN.md) |
| 4 | Do the ETF/HTF patterns ship in `cppsatd.data.extraction.zip`? If not, email the authors **this week** | Rowshan | [01](01_ROWSHAN_MANNAN.md) |
| 5 | University GPU server CUDA version — re-pin torch to match before W2 | Hamim | [02](02_HAMIM_SAAD_AL_RAJI.md) |
