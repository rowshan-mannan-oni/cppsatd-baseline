# Deduplication Report

**Owner:** Rowshan · **Due:** W0 · **Status:** TEMPLATE — not yet run
**Hard G0 blocker: splits are not frozen until this file has real numbers in it.**

Why this is the highest-value analysis of the whole project: CASTI's de-duplication
removed roughly 43% of their working set and *changed their conclusions*. Five large,
mature C++ repos share enormous amounts of boilerplate. An exact-duplicate `commenttext`
leaking across train/test silently inflates every number the team produces for six weeks
(risk R1) — and finding out at G4 means re-running everything.

## 1. Exact duplicates on raw `commenttext`

| Scope | Groups | Rows in groups | Rows removable | % of set |
|---|---|---|---|---|
| Within the 35,098 manual set | | | | |
| Within candidates (18,973) | | | | |
| Within SATD only (13,044) | | | | |
| Cross-project (same text, ≥2 projects) | | | | |

Largest duplicate groups (paste the top 10 with counts — they are usually license headers
or generated-code banners, which is worth a sentence in the paper):

| Count | Projects | Comment text (truncated) |
|---|---|---|
| | | |

## 2. Near-duplicates

Normalisation must call `src.data.normalise_comment` — the same function `splits.py` uses,
so the dedup boundary and the split boundary cannot drift apart. Lowercase,
whitespace-collapse, strip `//` `/*` `*/` `*` markers.

| Scope | Groups | Rows in groups | % of set |
|---|---|---|---|
| Manual set, normalised | | | |
| Candidates, normalised | | | |

## 3. Conflicting labels within duplicate groups

If identical (or normalised-identical) comments ever carry different labels, that is a
**label-quality finding worth a paragraph in the paper**, not just a cleaning step.

| Conflict type | Groups affected | Rows affected |
|---|---|---|
| Same text, SATD vs non-SATD | | |
| Same text, different 5-class type | | |

Examples worth quoting in the paper:

| Comment text | Labels observed | Projects |
|---|---|---|
| | | |

## 4. Decision

- [ ] Exact-duplicate rate is **_____%** of the manual set.
- [ ] **> 5% → splits MUST be dedup-aware**: every duplicate group lands entirely on one
      side of every split. Record the grouping key used.
- [ ] Keep-or-drop decision: *(keep one representative per group / keep all but
      group-aware split / drop entirely)* — **with the rationale**, because the paper has
      to defend it and the choice changes the reported denominators.
- [ ] Denominators after the decision: T1 = ____, T1b = ____, T2 = ____.

Whatever is decided here goes into Threats to Validity → Internal as
"duplicate leakage (and what we did about it)".
