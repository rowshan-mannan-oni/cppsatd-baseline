# Personal Plan — Hamim Saad Al Raji (210042143)

**Role:** Training infrastructure owner · Primary encoder models · RQ1 & RQ2 core results · RQ4 class imbalance · Statistical testing
**Assumed load:** ~25 h/week — the heaviest on the team (correct this at the first Sunday sync)
**Read [00_GLOBAL_PLAN.md](00_GLOBAL_PLAN.md) first.** Its §3.3 model roster and §4 matrix are your work queue.

---

## Why you own what you own

Your reading was models + imbalance: Ren's CNN, Santos's LSTM, Chen's XGBoost, CodeBERT, CodeT5, MSR-2021 data balancing, SMOTE, Focal Loss. That is the full stack for RQ1, RQ2, and RQ4. You also build the harness everyone else runs on, which makes **W0 your most consequential week even though your results start in W2.**

**Your longest pole is W2.** Four models × three tasks × three seeds, plus leave-one-project-out. If W0's harness is sloppy, W2 becomes two weeks and the whole schedule slips into the TechDebt fallback. Build the harness properly the first time.

---

## W0 · Sat 25 Jul – Sun 2 Aug — Build the machine everyone runs on

Rowshan is freezing splits and writing `data/SCHEMA.md` this week. You can build against the schema before the splits land — parameterise the split path and stub it with random ids until his JSON arrives.

1. **Repo + environment.** Create the layout from the global plan §6. `requirements.txt` with **pinned versions** (`transformers`, `torch`, `peft`, `bitsandbytes`, `datasets`, `accelerate`, `scikit-learn`, `xgboost`, `scipy`). Verify the GPU server's CUDA version *first* and pin torch to match — a mismatched torch/CUDA pair on a shared server is the classic two-day loss.

2. **`src/registry.py` — append-only results writer.** Schema, exactly:
   ```
   run_id, timestamp, task, model, context, imbalance, split, seed,
   macro_f1, macro_f1_no_doc, per_class_f1_json, per_class_p_json,
   per_class_r_json, mcc, accuracy, config_hash, git_sha, wall_clock_s,
   predictions_path
   ```
   `predictions_path` matters: **McNemar's test needs paired per-example predictions**, and you cannot recover them from an F1 score. Save every run's test-set predictions to disk from day one, or you will re-run 200 jobs in W6 to get statistics.

3. **`src/train.py` — one entrypoint, config-driven.** A single YAML fully determines a run: task, model, context condition, imbalance strategy, split, seed, hyperparameters. No hardcoded paths, no notebook-only code. This is what lets W3 and W4 be a queue rather than three weeks of hand-editing.

4. **`scripts/runner.py` — the FIFO queue.** Polls `queue/`, executes each config, appends to the registry, moves the config to `queue/done/`, and continues on failure with the error logged. This is why nobody books GPU hours and why the card never idles overnight. Support `p0_`/`p1_`/`p2_` filename prefixes for priority.

5. **`src/metrics.py`** — macro-F1, macro-F1-excluding-Documentation, per-class P/R/F1, MCC, confusion matrix, McNemar's test, bootstrap CI (10,000 resamples). Write these now, with unit tests against hand-computed toy examples. A silently wrong macro-average is the kind of bug that survives to camera-ready.

6. **Toy end-to-end run.** CodeBERT, 500 examples, 1 epoch, T1, seed 13 → a row in `results.csv` and predictions on disk. **This is your G0 and it is what the whole team's schedule rests on.**

7. **Hyperparameter defaults, fixed once** (from CodeBERT/CodeT5 conventions, and matching Sheikhaei et al. closely enough for comparability): AdamW, LR 2e-5, batch 16 (grad-accumulate to effective 32 if memory is tight), 5 epochs, linear warmup 10% then decay, max_len 512, early stopping on validation macro-F1. **Deviate only with a recorded reason.** Sheikhaei et al. tuned manually and listed it as a limitation; you avoid that criticism by fixing defaults up front and saying so.

> **Your G0:** repo + pinned env · registry with predictions saved · `train.py` config-driven · `runner.py` working · `metrics.py` unit-tested · toy run in the registry end-to-end.

---

## W1 · Mon 3 – Sun 9 Aug — B4 CNN + harden the harness

- **B4 — CNN over word embeddings.** This matters more than it looks: Ren et al.'s CNN is the baseline Sheikhaei et al. had to beat, and it *beat four of their six LLMs* on classification because classification data was scarce. On CppSATD the SATD training set is roughly 44× larger than the Python set Sheikhaei used for classification, so **whether the CNN's competitiveness disappears at scale is a real open question you get to answer.** Frame it that way, not as a throwaway baseline.
- Run B4 on T1, T1b, T2, 3 seeds, plus LOPO.
- **Harden the harness against Rowshan's real splits** as soon as they land. Verify: no row id appears in two splits; every T2 fold contains Documentation examples; class distributions match `data/COUNTS.md`. **Write this as an assertion in `src/data.py` that runs on every load.** Split leakage is risk R1 and it silently invalidates everything — an assertion is cheaper than a re-run.
- Confirm with Rowshan that duplicate groups do not straddle splits.

> **Your G1:** B4 in the registry across all tasks · split-integrity assertions live in `data.py` · harness validated on real splits.

---

## W2 · Mon 10 – Sun 16 Aug — RQ1 and RQ2. Your biggest week.

The core result of the paper. Queue it all Monday and let the runner work.

**Runs:** M1 (BERT-base), M2 (CodeBERT), M3 (CodeT5-base) × T1, T1b, T2 × C0 (comment only) × 3 seeds. Plus M2/M3 on all five LOPO configurations. Mainul queues M4 (Flan-T5-base) in parallel — coordinate so you are not both flooding `p0_`.

Estimated ≈ 60 runs. On a 24 GB card at ~20–40 min per T1 run and ~10 min per T2 fold, that fits inside the week with room to re-run failures.

**Three things to watch, not just collect:**

1. **M1 vs M2 is a real result.** BERT-base saw no code; CodeBERT saw six languages, **none of them C++**. The gap between them measures what code-pretraining buys on a language the code model never saw. CodeBERT only "generalised reasonably" to unseen C# and lost to a structure-aware model there — so a small or negative gap is a plausible, publishable finding, not a bug. Report it either way.

2. **Documentation will probably score 0.000 F1.** Sheikhaei got 0.0–0.23 on 15 examples; Sutoyo got 0.000 on 20. With 46 examples and 4–5 per fold, expect the same. **This is a result.** Do not chase it in W2 — it is RQ4's entire reason for existing in W4.

3. **If transformers do not beat B0–B4 on T1b, stop.** Do not proceed to W3. That is a pipeline bug, a leakage problem, or a label-loading error — not a finding. Diagnose it before spending W3's compute on top of a broken foundation.

> **Your G2:** **RQ1 and RQ2 answered.** M1/M2/M3 in the registry, all tasks, 3 seeds, plus LOPO. Confusion matrices generated. Handover note to Mainul on which of M2/M3 is stronger, so he sweeps context on the better one first.

---

## W3 · Mon 17 – Sun 23 Aug — Support week, and RQ4 preparation

Mainul owns the GPU for the RQ3 context sweep. You have a lighter week — use it to make W4 fast.

- **Write `src/imbalance.py` completely, before you need it:**
  - `I1` inverse-frequency class weighting (`weight = N / (n_classes * n_c)`)
  - `I2` multiclass focal loss, `FL = -α_t(1-p_t)^γ log(p_t)`, γ sweepable over {0.5, 2, 5}. **Note in the code and the paper that Lin et al. only ever demonstrated the binary formulation** — they called the multiclass extension "straightforward" but never showed it. Your multiclass focal loss on code-comment text is a genuine, previously undemonstrated extension, and worth one sentence of credit in the Discussion.
  - `I4` SMOTE over CodeBERT `[CLS]` embeddings — freeze the encoder, extract embeddings, SMOTE in that space, train a classifier head. **You cannot SMOTE raw text.** Also flag Chawla et al.'s own SMOTE-NC failure case: few, high-variance minority anchors break interpolation, and 46 anchors is squarely in that regime. Predict the failure in writing before you run it.
- **Generate augmented data for I3 and I5 now** so W4 is pure training:
  - `I3` EDA (synonym replacement, random insertion/swap/deletion) class-conditional on Defect/Test/Documentation only, α and n_aug per Wei & Zou's size table.
  - `I5` local-LLM paraphrase — coordinate with Mainul, who has the Qwen-Coder pipeline up. Sutoyo et al.'s AugGPT prompt design (explicit context + developer persona, training-split only, per-class multipliers toward the majority size) is directly reusable; the difference is that **ours is a local model, so it is free and reproducible where theirs was a paid API.** That is a stated methodological improvement, so say it in the paper.
- **Do the label-noise inspection now, not after the results.** Sample 50 augmented comments (25 EDA, 25 LLM), hand-check each for label correctness, report the rate. Chen et al. found 3.4–8.7% mislabelled; WordNet has no synonym for `nullptr` or `mutex_`. **Two hours here pre-empts the most likely reviewer rejection of RQ4.** Write the number into `runs/AUGMENTATION_NOISE.md`.
- Run leftover LOPO configurations in whatever queue slack exists.

> **Your G3:** `imbalance.py` complete and unit-tested · augmented datasets generated · label-noise rate measured and written up.

---

## W4 · Mon 24 – Sun 30 Aug — RQ4, and start writing

**Runs:** I0–I5 × M2, M3 × T2 × 3 seeds ≈ 36 configurations × 10 folds. Queue Monday.

**State your predictions before you look at the results** — this is what makes either outcome informative rather than a fishing expedition. Write them in `runs/RQ4_PREDICTIONS.md` on Monday:
- I1 (class weighting) gives a modest reliable gain — CASTI used it as a cheap default.
- I2 (focal loss) beats I1 — Lin et al. beat hard-example mining by ~3.2 AP.
- I3 (EDA) gives little — **Wei & Zou explicitly say EDA's benefit is likely negligible for pretrained models like BERT**, which is exactly what M2/M3 are.
- I4 (SMOTE) is unreliable on Documentation — 46 anchors, per Chawla's own SMOTE-NC caveat.
- I5 (LLM paraphrase) helps most — but Sutoyo et al.'s 0.000 → 0.842 from paraphrasing 20 examples is implausibly large and **should be treated as a hypothesis to test, not a result to reproduce.**

Also in W4:
- Build `scripts/make_tables.py` with Rowshan. You know the registry, he knows the paper's needs. **No number ever typed into the .tex by hand.**
- Write the **Results (RQ1, RQ2, RQ4)** subsections and the **RQ4 half of the Discussion**.
- Write the **Implementation/Setup** subsection: exact hyperparameters, seeds, hardware, wall-clock. This is what makes the paper reproducible and it takes 90 minutes if you do it now and three hours if you reconstruct it in W7.

> **Your G4:** **RQ4 answered** · predictions file written *before* results · noise rate reported · `make_tables.py` working · your Results and Setup subsections drafted.

---

## W5 · Mon 31 Aug – Sun 6 Sep — Statistics, RQ5, and finish your writing

- **Statistical testing.** McNemar's test on paired predictions for every model-vs-baseline and model-vs-model comparison on T1/T1b. Bootstrap 95% CIs on macro-F1 for T2. This is why you saved predictions in W0. **Report effect direction and significance, and do not call a 0.4-point macro-F1 difference an improvement** if the CIs overlap — reviewers check this, and overclaiming a null result is worse than reporting it.
- **RQ5 if green-lit at G4.** Train M2 on Rowshan's mapped, comment-only Maldonado-62k; evaluate on CppSATD. Report absolute and relative macro-F1 drop against the C++-trained comment-only model — **that is the correct control, not your best context-using model**, since Maldonado has no code context. Roughly 6 runs, half a day.
- **Section drafts to Rowshan by Wed 2 Sep.** He is integrating and cannot start on Sunday.

> **Your G5:** all statistical tests in the tables · RQ5 done or formally cut · your sections delivered to Rowshan by Wed 2 Sep.

---

## W6 · Mon 7 – Sun 13 Sep — Review and re-runs

- Cross-review Mainul's RQ3 sections and Rowshan's Threats to Validity.
- **Reproducibility self-test:** pick three reported numbers at random and re-run them from their configs on a clean checkout. If any fails to reproduce within seed noise, that is a blocking bug — find it now, not after acceptance.
- Fix whatever the supervisor and mock review surface in your sections.
- Verify every table cell traces to a `run_id` in `results.csv`.

> **Your G6:** three random numbers reproduced from clean · review comments addressed · every table cell traceable.

---

## W7–W8 · Mon 14 – Fri 25 Sep — Artifact and support

- Finalise the code artifact with Rowshan: README, `reproduce.sh`, pinned environment, split JSONs, all configs, `results.csv`. **Test it in a fresh virtualenv on a machine that is not yours.**
- Anonymise the repo for anonymous.4open.science — check for your name in commit messages, author fields, notebook metadata, and file paths.
- Support Rowshan on format compliance and the reference audit.
- Be available Mon 21 – Fri 25 Sep for last-minute number checks.

---

## Your risk list

| Risk | Your response |
|---|---|
| **Harness is sloppy → W2 becomes two weeks** | Do not start W2 until the toy run works end-to-end. A day in W0 saves a week in W2 |
| **Predictions not saved → statistics impossible** | `predictions_path` in the registry from W0. Non-negotiable |
| **Split leakage inflates everything** | Assertions in `data.py` on every load, from W1. Fail loudly |
| **CUDA/torch mismatch on the shared server** | Check the server's CUDA version *before* pinning torch, in W0 |
| **GPU contention with Mainul** | The `queue/` + `runner.py` design exists for this. Never `ssh` in and launch a job by hand |
| **Documentation class scores 0.000 and it feels like failure** | It is a result, and it is RQ4's whole purpose. Sheikhaei and Sutoyo both hit it. Report it honestly |
| **Chasing marginal gains instead of writing** | Your writing deliverable is W4, not W7. Results without prose is not a paper |
| **Server unavailable >48 h** | M1–M4 fall back to Colab/Kaggle T4 at batch 8 + grad-accumulation to effective 32. Only the 7B work hard-requires the 24 GB card |
