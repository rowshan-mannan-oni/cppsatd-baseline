# Personal Plan — Rowshan Mannan (210042145)

**Role:** Project lead · Dataset & evaluation-protocol owner · Non-neural baselines · Cross-language transfer · Threats to validity · Artifact release & submission logistics
**Assumed load:** ~15–18 h/week (correct this at the first Sunday sync)
**Read [00_GLOBAL_PLAN.md](00_GLOBAL_PLAN.md) first.** §3.1 there is your section of the paper.

---

## Why you own what you own

Your reading was foundation + dataset: Potdar & Shihab, Maldonado ×2, the CppSATD descriptor, PENTACET, Wohlin. That is exactly the knowledge needed to (a) validate the dataset nobody else on the team has read closely, (b) build the keyword baselines whose lineage runs Potdar → PENTACET → CppSATD, (c) own Maldonado-62k for RQ5, and (d) write Threats to Validity properly. You are also the only person who has read the *construction* of the dataset carefully enough to catch the ceiling problem in §3.1 — which is why that argument is yours to defend.

**Your one veto.** If any draft claims "our model beats the keyword baseline at detection" without the §3.1 caveat attached, you strike it. That claim, unqualified, gets the paper rejected. Nobody overrules you on this.

---

## W0 · Sat 25 Jul – Sun 2 Aug — Own the dataset

This is your heaviest week and it is **blocking for both teammates.** Hamim cannot build the harness against an unknown schema and Mainul cannot build context variants against unfrozen splits. Target: finish by **Friday 31 July**, not Sunday.

1. **Acquire and pin.** Download from **`10.5281/zenodo.15562944`** (not the April `15284981`). Record the record's exact version string and file checksums in `data/raw/PROVENANCE.md`. Confirm the license is CC BY 4.0. If Zenodo shows a newer version, use "latest" and update the DOI everywhere in one commit.

2. **Reproduce every published count.** Against `manual_annotations.csv`, verify:

   | Claim | Expected |
   |---|---|
   | total comments (`cppsatd.csv`) | 531,367 |
   | manually annotated | 35,098 |
   | candidate SATD (ETF+HTF) | 18,973 = 13,739 + 5,234 |
   | sampled non-candidates | 16,125 |
   | confirmed SATD | 13,044 |
   | Design/Code | 8,225 |
   | Requirement | 3,913 |
   | Defect | 438 |
   | Test | 422 |
   | Documentation | 46 |

   Write `data/COUNTS.md` with expected vs actual side by side. **Every mismatch is documented, never silently accepted** — the paper cites these numbers and a reviewer with the CSV open will check them. Also resolve the 13,044 vs 13,069 discrepancy explicitly (25 additional SATD found inside the NON-SATD sample; state which figure each table uses and why).

3. **Deduplication analysis — the highest-value thing you do all project.** CASTI's de-duplication removed roughly 43% of their working set and changed their conclusions. Five large C++ repos will share enormous amounts of boilerplate.
   - Count exact-duplicate `commenttext` within and across the five projects.
   - Count near-duplicates (normalised: lowercased, whitespace-collapsed, comment markers stripped).
   - Check whether duplicate groups ever carry **conflicting labels** — if yes, that is a label-quality finding worth a paragraph.
   - Deliverable: `data/DEDUP_REPORT.md` with the numbers and your keep/drop decision, plus the rationale.
   - **If exact duplicates exceed 5%, splits must be dedup-aware.** Any duplicate group must land entirely on one side of the split. Otherwise every number the team produces for the next six weeks is inflated, and finding out at G4 means re-running everything.

4. **Build and freeze the splits** (`src/splits.py`, run once). Emit JSON row-id lists to `data/splits/`, committed:
   - `t1_strat_{train,val,test}.json` — 70/15/15 stratified on the binary label, 35,098 rows
   - `t1b_strat_{train,val,test}.json` — 70/15/15 stratified, 18,973 candidates
   - `t2_folds.json` — stratified 10-fold on the 13,044 SATD rows, 5-class label
   - `lopo_{project}.json` — five leave-one-project-out configurations
   - Verify every fold contains ≥1 Documentation example and record the per-fold class counts in the file. With 46 examples and 10 folds you get 4–5 per fold; if any fold has zero, re-stratify.

5. **Compute the §3.1 keyword ceiling.** The exact confusion matrix for ETF/HTF applied to the 35,098-row manual set, and to the 18,973 candidates. Expected roughly P=0.687 / R=0.998 / F1=0.815 on the full set — **verify, don't assume**. This becomes the paper's Table 1 and it anchors the whole RQ1 argument.

6. **Write `data/SCHEMA.md`** — the seven fields, their types, null rates, `preceding_code`/`succeeding_code` length distributions in lines and tokens. Hamim and Mainul both build against this. The token-length distribution in particular determines how much of C4 (full context) actually survives CodeBERT's 512-token limit — Mainul needs that number in W3.

7. **Supervisor briefing.** One page: ICSEA 2026 is closed, SANER 2027 is the target (paper 25 Sep), here is the gate schedule, here are the review points where we need you (after G0, G2, G4, G5, G6). Get explicit sign-off on the venue.

> **Your G0:** COUNTS.md · DEDUP_REPORT.md · SCHEMA.md · PROVENANCE.md · splits frozen and committed · keyword confusion matrices computed · supervisor signed off.

---

## W1 · Mon 3 – Sun 9 Aug — Non-neural baselines

`src/baselines.py`, all writing to the shared registry via `registry.py`.

- **B0 — ETF/HTF patterns.** Extract the 21 ETF + 656 HTF patterns from the CppSATD replication package (they ship with it; do not re-derive from PENTACET). Run on T1, T1b, T2. Note that on T2 the patterns give you almost nothing — keyword approaches score ~0.16 F1 on categorisation per Sutoyo & Capiluppi's review — and that low number is worth reporting precisely because it shows the five-class task genuinely needs learning.
- **B1 — MAT.** Tag matching on TODO/FIXME/XXX/HACK. Four lines of code, and per Guo et al. repeatedly the strongest *unsupervised* baseline in the Java literature. Report it because it is free and because reviewers ask for it.
- **B2 — TF-IDF + LinearSVC.** Word 1–2 grams, char 3–5 grams as a second feature set, `class_weight='balanced'`.
- **B3 — TF-IDF + CHI(top 10%) + XGBoost.** Deliberately mirrors Chen et al. 2022 so the paper has a like-for-like classical reference. Their reported MacroF ≈ 55.77% on Java three-class is the number to contextualise against.
- All of B2/B3 on 3 seeds; all four baselines on T1, T1b, T2, plus leave-one-project-out.

> **Your G1:** B0–B3 rows in `runs/results.csv` for all three tasks and LOPO · Table 1 (keyword ceiling) and Table 2 (baselines) rendering from `make_tables.py`.

---

## W2 · Mon 10 – Sun 16 Aug — Write the sections only you can write

Hamim owns the GPU this week. You write, while the details are fresh.

- **Dataset section** — draft complete, using your own verified counts, not the descriptor's abstract.
- **Study Design section** — including **§3.1's ceiling argument in full.** Do not soften it. The structure is: here is how the dataset was built → therefore keyword recall is ~1.0 by construction → therefore full-set detection F1 is not a measure of learning → therefore we report T1b as our primary detection result, and T1 only for comparability with Java work. Three paragraphs, one table.
- **Threats to Validity** — first pass, structured on Wohlin et al.'s four categories:
  - *Internal:* duplicate leakage (and what you did about it); single-first-annotator type labels in the source dataset; manual hyperparameter tuning.
  - *External:* five large, mature, popular repos only — the descriptor authors flag this themselves; Java→C++ generality; five projects is not "C++".
  - *Construct:* **the ceiling** (SATD positives are pattern-matched by construction, so the positive class is defined by the baseline we compare against); C++ absent from CodeBERT and CodeT5 pretraining; macro-F1 on a 46-example class is a high-variance estimator.
  - *Conclusion:* 3 seeds is few; 10-fold on 46 examples gives 4–5 test cases per fold; McNemar and bootstrap CIs are what we do about it.
- **Related Work** — the foundational half (Potdar → Maldonado ×2 → PENTACET → CppSATD). Mainul writes the ML/LLM/context half; agree the seam now so you do not both write the same paragraph.

> **Your G2:** Dataset, Study Design, and Threats sections drafted; Related Work foundational half drafted.

---

## W3 · Mon 17 – Sun 23 Aug — RQ5 preparation (conditional)

RQ5 is not green-lit until G4, but the *data* work has to happen now or it will never fit. Cap this at 8 hours.

- Acquire **Maldonado-62k** from the Ren et al. 2019 reproduction package. Several lightly corrected variants circulate (original 4,071 SATD; Jitterbug-corrected 4,497) — **pin one, record which, and say so in the paper.** Mixing variants silently is a real and common error here.
- **Label mapping** Maldonado → CppSATD. Maldonado's design and requirement debt map onto CppSATD's merged Design/Code and Requirement. Write the mapping table explicitly in `data/RQ5_MAPPING.md`, including what you do with defect/documentation/test, and where the mapping is lossy. A hand-waved mapping makes RQ5 unpublishable.
- **State the asymmetry:** Maldonado-62k has **no code context**. So RQ5 is necessarily a comment-only experiment, and cannot be compared against your best context-using C++ model. Fix that in the design now rather than discovering it in the results.
- Hand a clean, mapped, comment-only Java training set to Hamim by **Sun 23 Aug**.

> **Your G3:** Maldonado-62k pinned and documented · mapping table written · Java training set handed off · RQ5 recommendation (go/no-go) written for the G4 decision.

---

## W4 · Mon 24 – Sun 30 Aug — Paper skeleton + artifact scaffolding

- **Own the LaTeX.** Set up `paper/main.tex` as `\documentclass[10pt,conference]{IEEEtran}` — **no compsoc, no compsocconf**; SANER desk-rejects for this. Every section stubbed. Every table `\input{}` from `paper/tables/`.
- Write `scripts/make_tables.py` with Hamim (he knows the registry schema, you know what the paper needs). **Enforce the rule that no number is ever typed into the .tex by hand.**
- Draft **Introduction** and **Conclusion**. The Introduction leads with the six contributions from the global plan's §2 in that order.
- **Artifact scaffolding:** README, `requirements.txt` with pinned versions, environment capture, and a `reproduce.sh` that regenerates the headline table from scratch. Test it in a clean virtualenv — an artifact that only runs on your machine is worse than none.
- Run LOPO for whatever configurations Hamim's queue has not absorbed.

> **Your G4:** LaTeX skeleton compiles with real auto-generated tables · Intro and Conclusion drafted · artifact scaffolding tested clean · RQ5 go/no-go recorded.

---

## W5 · Mon 31 Aug – Sun 6 Sep — Assemble the complete draft

You are the integrator this week. Hamim and Mainul hand you results and prose; you make it one paper with one voice.

- Merge all sections. Fix voice, tense, and terminology drift (pick one of "identification"/"detection" and one of "categorisation"/"classification" and enforce it globally — the literature uses both interchangeably and mixing them inside one paper reads as carelessness).
- Write **Results** narrative around the final tables.
- Trim to 10 pages. You are the one who decides what gets cut; expect to cut a table into the appendix or the artifact.
- **Sunday 6 Sep, at the sync: you call G5.** Complete draft, or switch to TechDebt/MSR. Your call, made honestly. A draft with three TODOs is not a complete draft.

> **Your G5:** complete draft v1 · your G5 verdict delivered and acted on.

---

## W6 · Mon 7 – Sun 13 Sep — Review coordination

- Send the draft to the supervisor **Monday morning**, not midweek. They need the whole week.
- Run the **three-way cross-review**: each of you reviews the two sections you did not write. You review Hamim's RQ4 and Mainul's RQ3.
- Run the **mock review**: fill in SANER's actual review form for your own paper and score it. Where you would score it low, that is what W7 fixes.
- Maintain a **review-response table**: every comment either resolved (with the commit) or explicitly declined (with the reason). Nothing silently dropped.

> **Your G6:** supervisor comments received and triaged · cross-review done · mock review scored · response table complete.

---

## W7 · Mon 14 – Sun 20 Sep — Compliance, and you are the last line

- **Double-anonymity scrub.** Author names, affiliations, IUT logo, acknowledgements, funding, self-citations rewritten to third person, PDF metadata (`pdfauthor`, `pdftitle`, producer strings), and **no identifying URLs** — the artifact link must be anonymous.4open.science, tested from a logged-out browser.
- **Format check.** 10pt conference IEEEtran, ≤10 pages + ≤2 references-only pages, PDF renders on a machine that is not yours.
- **Data Availability statement** after the Conclusion.
- **Reference audit.** Every entry verified against the primary source. Specifically: do **not** cite the "Yu et al. 2023 GAN-based EMSE" paper — it could not be verified and does not appear to exist. `Proposal.md` §11 lists it; it is removed. If you need GAN-adjacent oversampling, the verified citation is Zhu et al., "SCGRU", JSS 195:111514, 2023.
- **Re-run the novelty check.** Google Scholar and Semantic Scholar "cited by" on arXiv:2505.01136; GitHub search for "CppSATD". Record the date and result in the repo. If a scoop appeared, fire R2 from the risk register — do not just hope reviewers missed it.

> **Your G7:** anonymised, compliant, ≤12-page PDF · references audited · novelty confirmed · abstract final.

---

## W8 · Mon 21 – Fri 25 Sep — Submit

- **Mon 21 Sep** — submit the abstract to EasyChair (`saner2027`). **Missing this forfeits the paper deadline entirely.** Do it Monday morning.
- **Wed 23 Sep** — freeze the PDF. No more edits.
- **Fri 25 Sep** — submit with ≥12 hours' margin. AoE is UTC−12, so do not treat it as "Friday night in Dhaka".
- Archive the confirmation email. Tag the repo `saner2027-submission`.

> **Your G8:** submitted · confirmation archived · repo tagged.

---

## Your risk list

| Risk | Your response |
|---|---|
| W0 overruns and blocks both teammates | Target Friday 31 July. If splits are not frozen by then, hand the dedup analysis to Mainul and finish the splits yourself — splits are the blocking half |
| Published counts do not match the CSV | Document every mismatch in COUNTS.md and use *your* verified numbers in the paper. Never quote the abstract over the data |
| The §3.1 argument gets diluted in editing | You have veto power. Use it |
| RQ5 label mapping turns out lossy | Recommend no-go at G4. A weak RQ5 damages the paper more than its absence |
| You become the bottleneck as integrator in W5 | Demand section drafts by **Wed 2 Sep**, not Sunday. Enforce it at the 30 Aug sync |
| Reference errors from secondary summaries | Every citation traced to the primary source in W7. The `Proposal.md` reminder is right: nothing cited that you have not personally confirmed |
