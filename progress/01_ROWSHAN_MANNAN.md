# Progress — Rowshan Mannan (210042145)

**Plan:** [01_ROWSHAN_MANNAN.md](../01_ROWSHAN_MANNAN.md) · **Updated:** Sat 25 Jul 2026
**Current week:** W0 (Sat 25 Jul – Sun 2 Aug) · **Personal target:** Fri 31 Jul, not Sunday
**W0 items complete: 0 / 7** (1 partial) · **Gates passed: 0 / 9**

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
| 2 | Reproduce published counts | `data/COUNTS.md` | ⬜ not started (template ready) |
| 3 | Deduplication analysis | `data/DEDUP_REPORT.md` | ⬜ not started (template ready) |
| 4 | Build and freeze splits | `data/splits/*.json` | ⬜ not started (`splits.py` is a stub) |
| 5 | Keyword ceiling (§3.1) | Table 1 confusion matrices | ⬜ not started |
| 6 | Schema documentation | `data/SCHEMA.md` | ⬜ not started (template ready) |
| 7 | Supervisor briefing | venue sign-off | ⬜ not started |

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
| Dataset download | items 2–6 | you are handling this yourself |
| Supervisor's calendar | item 7 | **send the one-pager early** — the reply takes days, the writing takes 20 min |
| ETF/HTF patterns (21 + 656) | item 5, and B0 in W1 | may be inside `cppsatd.data.extraction.zip`, already on disk. **Check this week** — if absent, email the authors now, not in W1 |

---

## Blocking

| Who | Waiting on | Needed by |
|---|---|---|
| **Hamim** | `SCHEMA.md` field names — he builds `data.py`/`train.py` against them | ASAP; stubbing with random ids until then |
| **Hamim** | frozen splits + `COUNTS.md` — his W1 split-integrity assertions check distributions against your counts | Sun 2 Aug (his W1 starts Mon 3rd) |
| **Mainul** | `SCHEMA.md` **token-length distributions** for both code fields | **Fri 31 Jul** — he asks explicitly |

Mainul's is the sharpest: his symmetric-truncation design for C4 is undesignable without
those distributions, and if full context rarely exceeds 16 lines then C3 and C4 collapse
into one condition and one gets dropped. That call belongs in W0.

**Suggested order** (dependency order, not plan order): PROVENANCE → SCHEMA fields
*(ping Hamim)* → SCHEMA token distributions *(ping Mainul)* → COUNTS → DEDUP → splits →
keyword ceiling. The last four are strictly sequential.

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
