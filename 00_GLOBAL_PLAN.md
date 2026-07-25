# Global Plan — First ML/LLM Baseline for SATD on CppSATD

**Team:** Rowshan Mannan (210042145) · Hamim Saad Al Raji (210042143) · MD Mainul Hasan (210042173)
**Institution:** Islamic University of Technology, Dept. of CSE · Supervisor: on board (co-author)
**Plan written:** 25 July 2026 · **Primary target:** SANER 2027 Research Track, paper due **Fri 25 Sep 2026**
**Compute:** university GPU server, 24 GB+ single card

---

## 0. Read this first — what changed and what is now fixed

`Proposal.md` targets **ICSEA 2026 with an 8 June 2026 deadline**. Both facts are wrong and the plan below replaces them:

- ICSEA 2026's real deadline was **26 June 2026**. It has passed. The conference page advertises **no late or extended track**.
- ICSEA 2027 exists but its deadline is **7 June 2027** — eleven months away. Too slow.

**Novelty re-verified today (25 July 2026): still open.** No paper, preprint, or public repository trains or evaluates any model on CppSATD as a C++ SATD task. The descriptor paper (arXiv:2505.01136) still names "StarCoder or QwenCoder fine-tuned on this dataset" as future work. Citation indexes lag, so this check is repeated at Gate G7.

**Canonical dataset identifier resolved:** use **`10.5281/zenodo.15562944`** (May 2025). The April DOI `10.5281/zenodo.15284981` referenced in arXiv v1 is superseded. License **CC BY 4.0**. Cite 15562944 consistently everywhere.

---

## 1. Deadline ladder (all dates verified 25 July 2026)

| Priority | Venue | Abstract | **Paper** | Conference | Format |
|---|---|---|---|---|---|
| **1** | **SANER 2027 Research** | Mon 21 Sep 2026 | **Fri 25 Sep 2026** | Richmond VA, 9–12 Mar 2027 | IEEE 10+2p, double-anon |
| 2 | MSR 2027 Technical | Tue 20 Oct 2026 | Fri 23 Oct 2026 | Dublin, 26–27 Apr 2027 | ACM 10+2p, double-anon |
| 3 | TechDebt 2027 Technical | Mon 19 Oct 2026 | Mon 26 Oct 2026 | Dublin, 25–26 Apr 2027 | IEEE 10+2p / 5+2 short, double-anon |
| 4 | SANER 2027 ERA / Short&Poster | Mon 19 Oct 2026 | ~Oct 2026 | same as (1) | shorter |
| 5 | ICSEA 2027 (IARIA) | — | Sun 7 Jun 2027 | Porto, 26–30 Sep 2027 | 6–10p, low barrier |

**Why this ladder works.** Priorities 1–3 are all **IEEE/ACM 10+2 page, double-anonymous** conference format. One manuscript satisfies all three. Missing SANER costs you a reformat and four weeks, not a rewrite. Priority 3 additionally allows a **5-page short paper**, which is the honest fallback if the experiment matrix under-delivers.

**Hard switch rule.** The decision point is **Gate G5, Sunday 6 September**. If there is no complete end-to-end draft that day, switch the target to TechDebt/MSR (23–26 Oct) *on that day* and use the extra four weeks. Do not "push through" a slipping SANER deadline — a rushed submission burns the paper at all three venues, because a desk-rejected or badly-reviewed manuscript is harder to resubmit than a delayed one.

**Double-anonymous obligations (all of priorities 1–4).** No arXiv preprint and no public GitHub repo under your names before notification. No tweeting/posting the title. Review-time artifact goes to **anonymous.4open.science**; the named Zenodo release happens only after acceptance.

---

## 2. The paper we are writing

**Working title:** *Establishing the First ML and LLM Baseline for Self-Admitted Technical Debt Detection and Classification in C++*

**One-sentence claim:** CppSATD's 35,098 human-labelled C++ comments admit a strong transformer baseline for SATD detection and five-way classification; code context helps asymmetrically and only above a model-size threshold; and the extreme rare-class skew is best addressed by *X* rather than *Y*.

**Contribution list (what goes in the Introduction, in this order):**

1. **C1 — First baseline.** Detection and five-class classification results on CppSATD, against keyword, classical-ML, and CNN references. *(RQ1, RQ2)*
2. **C2 — The construction-ceiling correction.** A precise account of what "beating the keyword baseline" can and cannot mean on CppSATD, plus the re-framed evaluation this forces. **See §3.1 — this is the paper's methodological spine and its main defence against reviewer attack.**
3. **C3 — Directional code context.** First measurement of whether *preceding* and *succeeding* code contribute differently to SATD detection. **No prior work can answer this** — Sheikhaei et al. used file path / method signature / method body, CASTI used a single SoCCMiner block. CppSATD is the only dataset shipping the two directions as separate fields. *(RQ3)*
4. **C4 — Rare-class comparison.** Six imbalance strategies compared on a 179:1 skew, with a fully reproducible local-LLM augmentation replacing Sutoyo et al.'s paid, non-reproducible AugGPT. *(RQ4)*
5. **C5 — Reproducible artifact.** Frozen splits, configs, seeds, append-only run registry, Zenodo DOI.
6. **C6 — (stretch) Java→C++ transfer.** *(RQ5)*

C1–C5 constitute a complete, submittable paper. **C6 is cut at Gate G4 without discussion if C1–C5 are not fully green.**

---

## 3. Three decisions locked in Week 0. Do not relitigate them later.

### 3.1 The RQ1 construction ceiling — the single most important thing in this plan

Every one of CppSATD's 13,044 confirmed SATD comments **matched an ETF/HTF keyword pattern by construction**. The 16,125 non-candidate comments were sampled from pattern-*unmatched* comments and only 25 turned out to be SATD. Therefore, evaluated on the 35,098-row manual set, the dataset's own keyword detector scores approximately:

```
TP = 13,044   FP = 5,929   FN = 25   TN = 16,100
Precision ≈ 0.687    Recall ≈ 0.998    F1 ≈ 0.815
```

**Recall ≈ 1.0 is an artifact of how the dataset was built, not a property of keyword matching.** Three consequences the paper must own explicitly:

1. Any headline "our model beats keywords at detection" claim on the full manual set is **misleading** and a competent reviewer will say so. The keyword baseline cannot miss what was defined into existence by keyword matching.
2. The genuinely learnable task is **precision repair inside the candidate set**: discriminating the 13,044 true SATD from the 5,929 pattern-matched false positives — a 2.2:1 problem. This is exactly CASTI's contribution on Java (precision 0.884 → 0.936, false positives 41 → 19), and it is the correct framing of RQ1 here.
3. We therefore report **two detection tasks side by side**, and state the ceiling in the Study Design section, not buried in Threats to Validity:
   - **T1 (full-set detection)** on all 35,098 rows — reported *with* the caveat above, for comparability with the Java literature.
   - **T1b (candidate-set discrimination)** on the 18,973 candidates — the paper's *primary* detection result, because it is the only detection number on this dataset that measures learning rather than construction.

Turning a fatal reviewer objection into a stated contribution is worth more than any single F1 number in this paper. **Rowshan computes these exact keyword numbers in Week 0 and they go straight into the draft as Table 1.**

### 3.2 Evaluation protocol — frozen

| | Split | Why |
|---|---|---|
| **T1** full-set detection | stratified 70/15/15 | ample data |
| **T1b** candidate discrimination | stratified 70/15/15 | ample data |
| **T2** five-class classification | **stratified 10-fold CV** | Documentation has 46 examples; a single 15% test split gives 7 test cases and a meaningless F1. 10-fold matches Sheikhaei et al.'s classification protocol exactly, which we need for comparability. |
| **secondary, all tasks** | leave-one-project-out over {TensorFlow, ReactNative, Godot, Bitcoin, Swift} | Sutoyo & Capiluppi's decade review warns within-project evaluation overestimates real performance. This is the harder, more honest number and a cheap credibility win. |

- **Seeds: `{13, 42, 1337}`** on every reported configuration. Report **mean ± std**. A single-seed number never enters the paper.
- **Deduplicate before splitting.** CASTI's de-duplication removed ~43% of their working set and materially changed results. Five large C++ repos will contain heavily duplicated boilerplate comments. Exact-duplicate `commenttext` leaking across train/test will silently inflate everything. **Blocking Week-0 task; splits are not frozen until the dedup report exists.**
- **Metrics:** macro-F1 (headline), per-class P/R/F1, MCC, confusion matrices. Accuracy is reported only where prior work forces the comparison, and never alone.
- **Statistics:** McNemar's test on paired predictions for model-vs-model on T1/T1b; bootstrap 95% CIs (10,000 resamples) on macro-F1 for T2.
- **Documentation class:** report macro-F1 both **with and without** the 46-example Documentation class, so a 7-instance-per-fold category cannot dominate the narrative in either direction.

### 3.3 Model roster — frozen, 11 entries, no additions

| ID | Model | Owner | Role |
|---|---|---|---|
| B0 | ETF/HTF keyword patterns (21 ETF + 656 HTF) | Rowshan | the dataset's own detector; §3.1 |
| B1 | MAT tag matching (TODO/FIXME/XXX/HACK) | Rowshan | cheapest unsupervised reference |
| B2 | TF-IDF + LinearSVC | Rowshan | classical |
| B3 | TF-IDF + CHI(10%) + XGBoost | Rowshan | mirrors Chen et al. 2022 |
| B4 | CNN over word embeddings | Hamim | pre-LLM DL reference (Ren et al. analogue) |
| M1 | BERT-base | Hamim | isolates the effect of *code* pretraining |
| M2 | **CodeBERT** | Hamim | **primary** |
| M3 | **CodeT5-base** | Hamim | **primary** |
| M4 | Flan-T5-base | Mainul | Sheikhaei et al. comparability |
| M5 | Qwen-Coder 7B + QLoRA | Mainul | the descriptor authors' named target — *stretch* |
| M6 | Qwen-Coder 7B zero-/few-shot ICL | Mainul | in-context learning condition — *stretch* |

**Threat to state up front:** neither CodeBERT nor CodeT5 saw **C++** in pretraining. CodeBERT's C# generalisation result is the closest available evidence, and it *underperformed* a structure-aware model there. M1 (BERT-base) exists precisely to measure how much code-pretraining buys on a language the code models never saw. That comparison is a genuine result, not filler.

---

## 4. Frozen experiment matrix

**RQ3 context conditions** (`preceding_code` / `succeeding_code`, truncated to 512 tokens):

| ID | Input |
|---|---|
| C0 | comment only |
| C1 | comment + 1 line before + 1 line after |
| C2 | comment + 4 + 4 |
| C3 | comment + 16 + 16 |
| C4 | comment + full preceding + full succeeding |
| **C2p** | comment + 4 lines **preceding only** |
| **C2s** | comment + 4 lines **succeeding only** |

C2p/C2s are the **directional asymmetry probe (C3)** — the paper's most original single experiment. Sweeping sizes rather than toggling context on/off is a direct lesson from CASTI, which found the relationship non-monotonic (precision peaked at 1 line, F1 at the full block). A binary ablation would have landed in the middle of that curve and reported nothing.

**RQ4 imbalance strategies** (T2 only):

| ID | Strategy | Note |
|---|---|---|
| I0 | plain cross-entropy | control |
| I1 | inverse-frequency class weighting | CASTI's cheap baseline |
| I2 | focal loss, γ=2 α per-class | γ swept over {0.5, 2, 5}; multiclass focal loss on text is itself undemonstrated |
| I3 | EDA, class-conditional on Defect/Test/Documentation | Wei & Zou predict little gain on pretrained models — state that prediction *before* running, so either result is informative |
| I4 | SMOTE over CodeBERT `[CLS]` embeddings | SMOTE needs a continuous space; 46 anchors is near its documented failure regime |
| I5 | local-LLM paraphrase augmentation (Qwen-Coder) | replaces Sutoyo et al.'s paid AugGPT with a free reproducible pipeline — a stated methodological improvement |

**Mandatory augmentation sanity check.** Chen et al. found 3.4–8.7% of EDA-generated samples carried wrong labels. WordNet has no synonyms for `nullptr`, `mutex_`, or `SIGSEGV`. **Before any I3/I5 result is believed, hand-inspect 50 random augmented C++ comments and report the observed label-noise rate in the paper.** This is a two-hour task that pre-empts the most likely reviewer rejection of C4.

**Run count estimate:** ≈ 210 runs, ≈ 150–250 GPU-hours. Against roughly 1,000 available hours on one 24 GB card across six weeks, this is comfortable — provided the queue in §6 exists so the card never idles.

---

## 5. Nine-week schedule and gates

Each gate is a **binary check on Sunday**. Miss it and §7's escalation applies. No gate is passed "mostly".

### W0 · Sat 25 Jul – Sun 2 Aug — Foundation and lock-down
Download Zenodo 15562944. Reproduce every published count against the CSV. Dedup analysis. Freeze splits. Build repo + training harness + run queue. Compute the §3.1 keyword numbers. Brief the supervisor on the venue change.

> **G0:** counts reproduced · dedup report written · splits frozen and committed as JSON · harness runs a toy config end-to-end and writes to the registry · Table 1 (keyword ceiling) drafted · supervisor signed off on SANER 2027.

### W1 · Mon 3 – Sun 9 Aug — Baselines
B0–B4 on T1, T1b, T2.

> **G1:** all five baseline rows in `runs/results.csv` for all three tasks, 3 seeds where stochastic. The paper's first real results table auto-generates.

### W2 · Mon 10 – Sun 16 Aug — Primary encoders, comment-only
M1, M2, M3, M4 on T1, T1b, T2 at C0, 3 seeds. Leave-one-project-out for M2/M3.

> **G2:** **RQ1 and RQ2 answered.** If transformers do not beat B0–B4 on T1b, stop and diagnose before proceeding — that is a pipeline bug or a leakage problem, not a finding.

### W3 · Mon 17 – Sun 23 Aug — Context sweep
M2, M3 × C0–C4 + C2p/C2s on T1b and T2, 3 seeds. M4 on C0 and C4 for the size-threshold claim.

> **G3:** **RQ3 answered,** including the directional result.

### W4 · Mon 24 – Sun 30 Aug — Imbalance + paper skeleton
I0–I5 on M2/M3 for T2, 3 seeds. Augmentation label-noise inspection. **In parallel: full paper skeleton with every section stubbed and all tables wired to `make_tables.py`.**

> **G4:** **RQ4 answered** · augmentation noise rate reported · skeleton exists with real tables rendering · **RQ5 go/no-go decided.**

### W5 · Mon 31 Aug – Sun 6 Sep — Stretch + complete draft
M5 (QLoRA) and M6 (ICL). RQ5 only if green-lit at G4. **Everyone writes.**

> **G5 — THE CRITICAL GATE:** a **complete draft, every section written, every table final, no TODOs in the body.** Nineteen days before the deadline.
> **If G5 fails: switch target to TechDebt/MSR on Sunday 6 September. That day. No debate.**

### W6 · Mon 7 – Sun 13 Sep — Review and revision
Supervisor review. Three-way cross-review (each of you reviews the two sections you did *not* write). **Mock review against SANER's own review form,** scoring your own paper honestly. Statistical tests finalised. Anonymised artifact uploaded to anonymous.4open.science.

> **G6:** draft v2 with every review comment resolved or explicitly declined in writing · McNemar + bootstrap CIs in the tables · anonymous artifact link live and tested from a logged-out browser.

### W7 · Mon 14 – Sun 20 Sep — Compliance and polish
`\documentclass[10pt,conference]{IEEEtran}`, **no compsoc**. Page count within 10+2. Double-anonymity scrub (author names, affiliations, self-citations in third person, acknowledgements removed, PDF metadata clean, no identifying URLs). References complete and verified. Data Availability statement. Abstract written last. **Re-run the novelty check** (Scholar + Semantic Scholar "cited by" on arXiv:2505.01136, GitHub search "CppSATD").

> **G7:** submission-quality PDF, compliant, anonymous, ≤12 pages · abstract final · novelty confirmed still open.

### W8 · Mon 21 – Fri 25 Sep — Submit
- **Mon 21 Sep** — abstract submitted to EasyChair (`saner2027`). Non-negotiable; missing it forfeits the paper deadline.
- **Wed 23 Sep** — PDF frozen. No edits after this.
- **Fri 25 Sep** — submitted with **at least 12 hours** of margin against the AoE deadline.

> **G8:** submitted · confirmation email archived · repo tagged `saner2027-submission`.

---

## 6. Shared infrastructure contract

Three people, one GPU, one codebase. This is where student research projects actually die. The rules below are not optional.

```
cppsatd-baseline/
├── configs/            # one YAML per run — the atomic unit of an experiment
├── data/
│   ├── raw/            # cppsatd.csv, manual_annotations.csv   [gitignored]
│   └── splits/         # frozen row-id JSON                     [COMMITTED]
├── src/
│   ├── data.py         # load, clean, assemble context variants
│   ├── splits.py       # run once at W0, then never again
│   ├── baselines.py    # B0–B3
│   ├── train.py        # single entrypoint for B4, M1–M4
│   ├── train_qlora.py  # M5
│   ├── icl.py          # M6
│   ├── imbalance.py    # I1–I5
│   ├── metrics.py      # macro-F1, per-class, MCC, McNemar, bootstrap
│   └── registry.py     # append-only writer
├── runs/
│   ├── results.csv     # append-only, COMMITTED — the single source of truth
│   └── logs/           # [gitignored]
├── queue/              # drop a config here; runner picks it up FIFO
├── scripts/
│   ├── runner.py       # polls queue/, executes, appends to registry
│   └── make_tables.py  # results.csv -> paper/tables/*.tex
└── paper/
    ├── main.tex, refs.bib
    └── tables/         # AUTO-GENERATED — never hand-edited
```

**Five rules.**

1. **No number reaches the paper by hand.** Every table in `paper/tables/` is output by `make_tables.py` from `runs/results.csv`. Transcription is the most common source of wrong numbers in student papers and it is entirely avoidable.
2. **A run that is not in the registry did not happen.** `results.csv` columns: `run_id, timestamp, task, model, context, imbalance, split, seed, macro_f1, per_class_f1_json, mcc, accuracy, config_hash, git_sha, wall_clock_s`.
3. **`queue/` not calendars.** Nobody books GPU hours. You drop configs in `queue/`; `runner.py` executes FIFO and the card never idles. Prefix filenames `p0_`/`p1_`/`p2_` when priority matters.
4. **Splits are frozen at G0 and never regenerated.** If a split must change, it gets a new name and every affected run is re-executed. Silently changing a split invalidates every number already collected.
5. **Branch per person, PR to `main`, one reviewer.** No direct pushes to `main`. `src/` changes get read by one other person before merging.

**Weekly cadence:** 45-minute sync every **Sunday 20:00**, agenda fixed: (i) gate passed y/n, (ii) blockers, (iii) next week's queue. Supervisor gets a written one-page update after G0, G2, G4, G5, G6.

---

## 7. Risk register with firing triggers

| # | Risk | Trigger | Response |
|---|---|---|---|
| R1 | **Split leakage from duplicate comments** inflates every number | dedup report shows >5% exact duplicates | regenerate splits with dedup *before* G0; if discovered after G1, re-run everything — a leaked result is worse than no result |
| R2 | **Scooped** — someone publishes a CppSATD baseline | G7 novelty check finds one | pivot the framing to C3 (directional context) + C4 (imbalance), which survive a detection-baseline scoop intact; §3.1's ceiling analysis survives too |
| R3 | **§3.1 not taken seriously** and RQ1 is framed as "we beat keywords" | any draft claims this without the ceiling caveat | reviewer will reject. Rowshan has veto power over the RQ1 framing |
| R4 | **Documentation class produces 0.000 F1 everywhere** | observed at G2 | this is a *result*, not a failure — Sheikhaei got 0.0–0.23 on 15 examples, Sutoyo got 0.000 on 20. Report honestly, with and without the class, and let RQ4 be the story |
| R5 | **QLoRA 7B eats the schedule** | M5 not producing results by Wed 2 Sep | cut M5/M6. They are stretch. C1–C5 stands without them |
| R6 | **Uneven workload stalls a critical path** | any gate at risk on Thursday | reassign per §8's transferable-task list at the Sunday sync, not by silent heroics |
| R7 | **Augmentation gains are illusory** (label noise) | inspection shows >10% mislabelled | report the noise rate and discount the gain in the text; this *is* the finding, and it independently corroborates Chen et al. |
| R8 | **Draft slips past G5** | Sunday 6 Sep, no complete draft | switch to TechDebt/MSR that day. Four extra weeks, same manuscript format |
| R9 | **GPU server unavailable** (maintenance, contention) | >48 h of lost access | encoder models (M1–M4) fall back to Colab/Kaggle T4 at batch 8 + grad-accumulation; only M5/M6 hard-require the 24 GB card |
| R10 | **Double-anonymity broken** | any pre-notification public post | desk rejection. Nothing public under your names until 1 Dec 2026 |

---

## 8. Ownership and transferable tasks

| Area | Owner | Backup |
|---|---|---|
| Dataset, splits, dedup, keyword + classical baselines, RQ5, threats to validity, artifact release, submission logistics | **Rowshan** | Mainul |
| Training harness, run queue, registry, M1–M4, RQ1/RQ2 core, RQ4 imbalance, statistics | **Hamim** | Mainul |
| RQ3 context sweep + directional probe, M5/M6, Sheikhaei protocol fidelity, related work, discussion | **Mainul** | Hamim |

**Assumed weekly load** — Rowshan ≈ 15–18 h, Hamim ≈ 25 h, Mainul ≈ 20 h. You said the split is uneven but not who has the most bandwidth, so this is my assumption from the role structure. **Correct it at the first Sunday sync**; the split matters because Hamim's W2 is the longest pole in the schedule.

**Transferable if someone is overloaded:** B2/B3 classical baselines (Rowshan → Hamim), M4 Flan-T5 (Mainul → Hamim), leave-one-project-out runs (Hamim → Rowshan), I3/I5 augmentation generation (Hamim → Mainul), related work prose (Mainul → Rowshan). **Not transferable:** the harness (W0, Hamim) and the splits (W0, Rowshan) — both are single-owner, blocking, and must not be built twice.

---

## 9. Definition of done

- [ ] `results.csv` contains every reported number; every paper table generated by script
- [ ] 3 seeds, mean ± std, on every reported configuration
- [ ] Macro-F1 reported with **and** without the Documentation class
- [ ] Leave-one-project-out numbers reported alongside stratified
- [ ] §3.1 construction ceiling stated in **Study Design**, not only in Threats
- [ ] McNemar's test (T1/T1b) and bootstrap CIs (T2) in the tables
- [ ] Augmentation label-noise rate hand-measured and reported
- [ ] Threats to Validity covering all four Wohlin et al. categories: internal, external, construct, conclusion
- [ ] C++ absence from CodeBERT/CodeT5 pretraining named as an explicit construct threat
- [ ] Data Availability statement present; anonymous artifact live and tested logged-out
- [ ] `\documentclass[10pt,conference]{IEEEtran}`, no compsoc, ≤10+2 pages
- [ ] Fully anonymised, PDF metadata included
- [ ] Novelty re-checked within 7 days of submission
- [ ] Every cited paper personally read by at least one author; no statistic quoted from a secondary summary
- [ ] Supervisor has reviewed and approved the final PDF

---

## 10. After submission

- **Fri 25 Sep – Tue 1 Dec:** SANER review period. Use it for the ICSE/MSR-cycle backup (RQ5 if it was cut, or the extended results a journal version needs). Do not idle for ten weeks.
- **Tue 1 Dec 2026:** SANER notification. If accepted — camera-ready + author registration both **Fri 8 Jan 2027**, and only then does the arXiv preprint and named Zenodo release go public.
- **If rejected:** reviews in hand, resubmit to TechDebt 2027 (Oct 2027 cycle) or the ICSEA 2027 deadline of **7 June 2027**, which sits comfortably after a December rejection.
