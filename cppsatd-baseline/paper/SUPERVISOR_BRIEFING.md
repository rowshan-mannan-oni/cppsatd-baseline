# Supervisor Briefing — venue decision and gate schedule

**From:** Rowshan Mannan (210042145), on behalf of Hamim Saad Al Raji (210042143) and
MD Mainul Hasan (210042173)
**Date:** Sun 26 Jul 2026 · **One page. The ask is at the bottom.**

---

## 1. The venue has to change, and the replacement is already chosen

`Proposal.md` targeted **ICSEA 2026**. That deadline was **26 June 2026**; it has passed,
and the conference advertises no late or extended track. ICSEA 2027 closes **7 June 2027**,
eleven months out — too slow for work whose novelty window is open now.

**Proposed target: SANER 2027 Research Track.** Abstract **Mon 21 Sep 2026**, full paper
**Fri 25 Sep 2026**, conference Richmond VA, 9–12 Mar 2027. IEEE 10+2 pages,
double-anonymous.

**Why this one and not another.** SANER, MSR 2027 (23 Oct) and TechDebt 2027 (26 Oct) all
take the **same IEEE/ACM 10+2-page double-anonymous manuscript**. One paper satisfies all
three. Missing SANER therefore costs a reformat and four weeks, not a rewrite — so aiming
at the earliest of the three is the low-risk choice, not the aggressive one. TechDebt
additionally accepts a 5-page short paper, which is our honest fallback if the experiment
matrix under-delivers.

**We ask for a hard switch rule, not a hope.** At **Gate G5, Sunday 6 Sep**, if there is
no complete end-to-end draft, the target moves to TechDebt/MSR *that day*. Rowshan calls
it. A rushed SANER submission burns the paper at all three venues, because a badly
reviewed manuscript is harder to resubmit than a delayed one.

---

## 2. What the paper claims

**First ML and LLM baseline for SATD detection and classification in C++**, on CppSATD
(Zenodo `10.5281/zenodo.15562944`, CC BY 4.0, 35,098 human-labelled comments). Novelty
re-verified 25 Jul 2026 and re-checked at G7: no paper, preprint or public repository
trains any model on this dataset; the descriptor's own future work names it.

Five contributions make a complete paper (a sixth, Java→C++ transfer, is cut at G4 if the
others are not green):

1. First detection and 5-class baselines against keyword, classical-ML and CNN references.
2. **The construction-ceiling correction** — the methodological spine, see §3 below.
3. **Directional code context**: whether *preceding* and *succeeding* code contribute
   differently. No prior dataset ships the two directions separately, so no prior work can
   answer this.
4. Six rare-class strategies compared on a 179:1 skew.
5. A reproducible artifact: frozen splits, seeds, append-only run registry.

---

## 3. The one methodological point we want your view on

CppSATD's positive class was **built by keyword matching**: 21 "easy-to-find" and 656
"hard-to-find" patterns selected the 18,973 candidates that annotators then labelled. We
have now run those patterns ourselves and confirmed the consequence numerically:

| Keyword detector on the 35,098-row set | P | R | F1 |
|---|---|---|---|
| measured this week | 0.679 | **0.998** | 0.808 |

**Recall of 0.998 is an artifact of construction, not a property of keyword matching.**
The dataset can contain almost no SATD the patterns missed, because the patterns chose
what got looked at. So "our model beats the keyword baseline at detection on the full set"
is close to meaningless, and a SANER reviewer will say so.

Our response is to report the candidate-only task as the **primary** detection result and
the full-set task only for comparability with the Java literature, with the ceiling
argument stated in **Study Design**, not buried in Threats to Validity. We would like your
explicit endorsement of that framing, because it is the paper's main defence and it costs
us the headline number a less careful paper would claim.

One concrete illustration, found this week: the pattern file's last entry is `\?$`
("question mark at end of line"), but the authors' own loader chops the final character,
turning it into "contains a question mark anywhere". **1,319 comments — 7% of the entire
candidate set — are SATD candidates because they contain a `?`.**

---

## 4. Gate schedule, and where we need you

Nine weekly gates. A gate is binary; nothing passes "mostly".

| Gate | Due | Content | **You?** |
|---|---|---|---|
| **G0** | Sun 2 Aug | dataset owned, splits frozen, ceiling computed | ✅ **review needed** |
| G1 | Sun 9 Aug | baselines B0–B4 in the registry | |
| **G2** | Sun 16 Aug | RQ1 + RQ2 answered; Dataset/Study Design/Threats drafted | ✅ **review needed** |
| G3 | Sun 23 Aug | RQ3 answered, including the directional probe | |
| **G4** | Sun 30 Aug | RQ4 answered; LaTeX skeleton compiling; RQ5 go/no-go | ✅ **review needed** |
| **G5** | Sun 6 Sep | ⚠️ complete draft **or switch venue** | ✅ **the decision point** |
| **G6** | Sun 13 Sep | review and revision | ✅ **full read, sent Mon 7 Sep** |
| G7 | Sun 20 Sep | anonymity, compliance, reference audit | |
| G8 | Fri 25 Sep | submitted | |

**Five touch points: after G0, G2, G4, G5, G6.** The G6 draft reaches you **Monday 7 Sep**
so you have the whole week; everything else is a short read.

---

## 5. Status as of today (day 2 of 9 weeks)

Ahead of schedule. G0 is due Sun 2 Aug and its data half is **complete today**: dataset
acquired and checksum-verified against Zenodo, all published counts reproduced (531,367
and 35,098 exact), the keyword ceiling computed, splits built, frozen and hash-pinned.
The shared training harness is built and unit-tested (85 tests). Two findings already
changed the design — 18% of comments are exact duplicates, so all splits are dedup-aware;
and `preceding_code` is empty for 48% of rows, which constrains the directional study.

---

## 6. The ask

1. **Sign off on SANER 2027 as the target**, with the G5 hard-switch rule to
   TechDebt/MSR.
2. **Confirm the §3 framing** — candidate-only as the primary detection result, ceiling
   argument in Study Design.
3. **Hold the five review slots**: after G0 (this week), G2, G4, G5, and a full read of
   the draft in the week of Mon 7 Sep.
4. Confirm you are joining as **co-author**, and tell us the author-order convention you
   want. Submission is double-anonymous, so nothing is public before notification.

*Attached: `00_GLOBAL_PLAN.md` (full plan), `data/COUNTS.md` (verified counts and Table 1),
`data/DEDUP_REPORT.md`.*
