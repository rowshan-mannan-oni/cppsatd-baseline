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

| # | Decision | Owner | In | Status |
|---|---|---|---|---|
| 1 | Registry schema: §6's 15 columns vs the 19 in Hamim's plan (`predictions_path`, `macro_f1_no_doc`) | Hamim | [02](02_HAMIM_SAAD_AL_RAJI.md) | ✅ closed 26 Jul — **19 columns** |
| 2 | Context assembly lives in `src/context.py` or `src/data.py` | Mainul + Hamim | [03](03_MD_MAINUL_HASAN.md) | ✅ closed 26 Jul — **`src/context.py`**, Mainul. ⚠️ he has not been told |
| 3 | Dataset acquisition: canonical 5.1 GB bundle vs April standalone files + verification | Rowshan | [01](01_ROWSHAN_MANNAN.md) | ✅ closed 26 Jul — **April standalone files, May DOI cited**, `repos.zip` skipped |
| 4 | Do the ETF/HTF patterns ship in `cppsatd.data.extraction.zip`? If not, email the authors **this week** | Rowshan | [01](01_ROWSHAN_MANNAN.md) | ✅ closed 25 Jul — **yes, 21 + 656 exact.** No email needed |
| 5 | University GPU server CUDA version — re-pin torch to match before W2 | Hamim | [02](02_HAMIM_SAAD_AL_RAJI.md) | ⬜ **OPEN — the only one left, and now the top risk.** Nobody has verified server access at all (R9). W1 starts Mon 3 Aug |
| 6 | T1b split nesting: candidate subset of the T1 assignment vs an independent 70/15/15 | Rowshan | [01](01_ROWSHAN_MANNAN.md) | 🟡 **decided, open to objection at the Sunday sync.** Nested, so §3.1's T1-vs-T1b gap cannot be blamed on the draw. Splits are frozen — objecting means a new name and re-runs |
