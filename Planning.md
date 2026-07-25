# Establishing the First ML/LLM Baseline on CppSATD: Novelty Verdict, Reading List, and Execution Plan

## TL;DR
- **The project is still novel.** No paper, preprint, thesis, or public repository has trained or evaluated any ML/DL/LLM model *on the CppSATD dataset as a C++ SATD detection/classification task* — the descriptor paper (arXiv:2505.01136) explicitly trains no model and names "QwenCoder fine-tuned on this dataset" as future work. RQ1, RQ2, RQ4, and RQ5 are fully open; RQ3 (does code context help) is novel *for C++* but replicates a known Java finding, so frame it as an extension, not a discovery.
- **The ICSEA 2026 deadline has already passed.** The official ICSEA 2026 full-paper submission deadline was **June 26, 2026** (not June 8), and today is July 12, 2026. The team must pivot to a later venue — the strongest realistic targets are **SANER 2027** (papers ~Sept 2026), **MSR 2027**, or the **next IARIA ICSEA cycle**, unless IARIA grants a late/special-track extension (worth a direct email).
- **The evidence base is otherwise complete:** the primary template study (Sheikhaei et al., EMSE 2024) and its exact metrics, the canonical dataset facts and Zenodo DOI ambiguity, the imbalance/context/model literature, and concrete fine-tuning + statistics + open-science conventions are all verified below.

---

## Key Findings

1. **Novelty confirmed with high confidence.** The only located works citing CppSATD come from an adjacent scientific-software group and do not build a C++ SATD baseline; one merely folds CppSATD in as an auxiliary training-data ingredient. A "first ML/LLM baseline on CppSATD" is a genuine, defensible contribution.
2. **The venue plan is broken and must be reset.** ICSEA 2026's window closed on June 26, 2026. This is the single most consequential logistical fact for the team.
3. **The study design has a proven template.** Sheikhaei et al. (EMSE 2024) provide a directly transferable identification+classification setup on Java; the team's contribution is porting it (plus imbalance strategies and context ablation) to C++/CppSATD.
4. **The dataset is real, large, and context-rich, but the Zenodo DOI is ambiguous** — two DOIs appear in the sources; the team must confirm the latest canonical version.

---

## PART 1 — Novelty Verdict (with evidence)

**Verdict: FULLY NOVEL as of July 12, 2026**, with one qualification on RQ3.

No paper, preprint, thesis, or public repository has trained/evaluated an ML, deep-learning, or LLM model *on CppSATD as the target SATD detection/classification task* and reported C++ SATD results. The descriptor paper — Pham, Sridharan, Esposito & Lenarduzzi, "Descriptor: C++ Self-Admitted Technical Debt Dataset (CppSATD)," IEEE Data Descriptions 2025 (arXiv:2505.01136; DOI 10.1109/IEEEDATA.2025.3576339) — trains no model and explicitly frames model training as future work, stating the dataset "will open future work in applying supervised learning models for SATD detection in C++" and that baselines could be built "by using LLMs such as StarCoder or QwenCoder fine-tuned on this dataset."

Supporting evidence:
- **Citing works located (few, and none competing):** "Multi-Artifact Analysis of Self-Admitted Technical Debt in Scientific Software" (arXiv:2601.10850) uses CppSATD only as *one auxiliary training-data ingredient* (merged with SATDAUG and a scientific-debt dataset) for a *scientific-software* classifier spanning 900k+ artifacts; it reports no CppSATD-specific baseline. A companion paper, "Self-Admitted Technical Debt in Scientific Software" (arXiv:2603.15883), is a downstream prioritization/sentiment analysis, not a C++ detection benchmark.
- **"Hidden in Plain Sight" (arXiv:2511.01529, Sridharan et al.)** cites CppSATD but analyzes only the PENTACET *Java* dataset (225,000+ SATD instances from 9,000+ Java repos); it trains no model on CppSATD.
- **GitHub / Papers With Code:** no repository fine-tuning or evaluating a model on CppSATD for SATD detection was found.

**RQ-by-RQ status:**
- **RQ1 (binary SATD vs NON-SATD on CppSATD):** fully open.
- **RQ2 (five-class classification on CppSATD):** fully open.
- **RQ3 (does comment+code context beat comment-only?):** novel *for C++*, but the general effect is established on Java. Sheikhaei et al. (EMSE 2024) found context aided only *larger* models — their best classification result came from an ensemble fine-tuned Flan-T5-XL that fused code context with comments, reaching overall accuracy 0.668, while smaller Flan-T5 variants could be beaten by a CNN on per-category F1. Yonekura et al. (CASTI, ICPC 2025) used code context in a BERT detector to cut false positives on Java. Frame RQ3 as a C++ replication/extension leveraging CppSATD's unique preceding+succeeding code fields.
- **RQ4 (imbalance strategies on CppSATD):** fully open for C++.
- **RQ5 (Java→C++ cross-language transfer):** fully open; no Java-to-C++ SATD transfer study located.

**Caveat / self-check:** Citation indexes lag (only ~2 citers indexed so far). The team should re-run Google Scholar / Semantic Scholar "cited by" on arXiv:2505.01136 immediately before submission, and re-search GitHub for "CppSATD," to confirm no scoop appeared in the interim.

---

## PART 2 — Annotated Reading List

### 1. Foundational SATD
- **Potdar & Shihab**, "An Exploratory Study on Self-Admitted Technical Debt," ICSME 2014, pp. 91–100. The first SATD study: manually read 101,762 comments across four OSS projects (Eclipse, Chromium OS, Apache httpd, ArgoUML) to derive 62 recurring SATD comment patterns, finding 2.4–31% of files in a project contain SATD. Origin of the pattern-matching approach.
- **Maldonado & Shihab**, "Detecting and Quantifying Different Types of Self-Admitted Technical Debt," MTD 2015, pp. 9–15. Introduced the five SATD types (design, defect, documentation, requirement, test) used by CppSATD.
- **Maldonado, Shihab & Tsantalis**, "Using Natural Language Processing to Automatically Detect Self-Admitted Technical Debt," IEEE TSE 43(11):1044–1062, 2017 (DOI 10.1109/TSE.2017.2654244). Maximum-entropy NLP classifier; introduced the **Maldonado-62k** Java dataset (62,275 comments from 10 projects; ~4,071 SATD). The reference dataset for RQ5.
- **Huang, Shihab, Xia, Lo & Li**, "Identifying self-admitted technical debt in open source projects using text mining," EMSE 23(1):418–451, 2018. Text-mining / Vector-Space-Model supervised baseline; a standard comparison point.

### 2. The dataset descriptors
- **Pham, Sridharan, Esposito & Lenarduzzi**, "Descriptor: C++ Self-Admitted Technical Debt Dataset (CppSATD)," IEEE Data Descriptions 2025 (arXiv:2505.01136). The target dataset — "a dedicated C++ SATD dataset, comprising over 531,000 annotated comments and their source code contexts," the first extensive SATD dataset for C++. Trains no model.
- **Sridharan, Rantala & Mäntylä**, "PENTACET data — 23 million contextual code comments and 250,000 SATD comments," MSR 2023, pp. 412–416 (DOI 10.5281/zenodo.7767734). Java contextual dataset; source of the ETF (Easy-To-Find) / HTF (Hard-To-Find) keyword patterns used to build CppSATD.

### 3. ML/DL SATD detection on Java
- **Ren, Xing, Xia, Lo, Wang & Grundy**, "Neural Network-based Detection of Self-Admitted Technical Debt: From Performance to Explainability," ACM TOSEM 28(3):1–45, 2019 (DOI 10.1145/3324916). The CNN approach (62,566 comments, 10 projects) — the strongest pre-LLM baseline and the one Sheikhaei et al. beat. Its reproduction package also mirrors Maldonado-62k.
- **Santos, Júnior & de Mendonça Neto**, "Self-Admitted Technical Debt Classification using LSTM Neural Network," ITNG 2020, pp. 679–685. LSTM + Word2Vec baseline.
- **Chen, Yu, Fan, Wang & Chen**, "Multiclass Classification for Self-Admitted Technical Debt Based on XGBoost," IEEE Transactions on Reliability 71(3):1309–1324, 2022. Multiclass XGBoost on Java.
- **Guo et al.**, "MAT: A simple yet strong baseline for identifying self-admitted technical debt," arXiv:1910.13238 (2019); expanded as "How far have we progressed in identifying self-admitted technical debts? A comprehensive empirical study," ACM TOSEM 30(4):1–56, 2021. Unsupervised task-tag matching (TODO/FIXME/XXX/HACK); repeatedly the strongest unsupervised baseline (high precision, low recall). Include MAT as a cheap, must-have baseline.
- **Sharma, Shahbazi, Fard, Codabux & Vidoni**, "Self-admitted technical debt in R: detection and causes," Automated Software Engineering 29(2):53, 2022. Traditional ML, DNNs, and pre-trained models on a non-Java language — a useful precedent for the "new language" framing.
- *(Note: a widely cited "Yu et al. GAN-based EMSE 2023" SATD paper could NOT be verified; do not cite it without direct confirmation. Verified GAN-adjacent SATD work includes Zhu et al., "SCGRU: … text generation oversampling," JSS 195:111514, 2023.)*

### 4. LLM-based SATD (primary template study)
- **Sheikhaei, Tian, Wang & Xu**, "An empirical study on the effectiveness of large language models for SATD identification and classification," EMSE 29(6):159, 2024 (arXiv:2405.06806; DOI 10.1007/s10664-024-10548-3). **The team's primary template.** Models: BERT-base, CodeBERT, and Flan-T5 (small/base/large/XL), plus Flan-T5-XXL for in-context learning. Headline results (verbatim/near-verbatim): "all fine-tuned LLMs outperform the best existing non-LLM baseline, i.e., the CNN model, with a 4.4% to 7.2% improvement in F1 score"; the best identifier (fine-tuned Flan-T5-XL) reached F1 ≈ 0.839. For classification, the CNN "exhibited competitive results, even surpassing four of six LLMs," and the top classifier was an ensemble Flan-T5-XL fusing code context + comments at overall accuracy 0.668. Zero-shot ICL was 6.4–9.2% worse than fine-tuning; few-shot ICL with category descriptions beat zero-shot and even some smaller fine-tuned models. *(The 0.839 figure is corroborated by a citing paper; confirm against the results table.)*
- **Du, Yang, Shu, Huang, Wang & Xu**, "Multiclass Classification for Self-Admitted Technical Debt via Large Pre-Trained Language Model," Int. J. Software Engineering and Knowledge Engineering, 2025, pp. 835–860. Fine-tunes GPT-3.5-turbo for SATD multiclass on the Maldonado Java dataset (design/requirement/defect). Java only — not a CppSATD scoop, but a close methodological neighbor.

### 5. Other artifacts / cross-language
- **Li, Soliman & Avgeriou**, "Automatic identification of self-admitted technical debt from four different sources," 2023 (code comments, commit messages, pull requests, issue trackers).
- **Sutoyo & Capiluppi**, "SATDAUG — A Balanced and Augmented Dataset for Detecting Self-Admitted Technical Debt," MSR 2024, pp. 289–293. Multi-artifact augmented/balanced dataset (augments Li et al.); directly relevant to RQ4.

### 6. Class-imbalance techniques for SE text (RQ4)
- **Lin, Goyal, Girshick, He & Dollár**, "Focal Loss for Dense Object Detection," ICCV 2017. The focal-loss origin paper.
- **Chawla, Bowyer, Hall & Kegelmeyer**, "SMOTE: Synthetic Minority Over-sampling Technique," JAIR 16:321–357, 2002.
- **Wei & Zou**, "EDA: Easy Data Augmentation Techniques for Boosting Performance on Text Classification Tasks," EMNLP-IJCNLP 2019.
- **Sridharan, Mäntylä, Rantala & Claes**, "Data balancing improves self-admitted technical debt detection," MSR 2021, pp. 358–368. SATD-specific balancing (SMOTE + RF/XGB) — strong precedent for RQ4.
- **Sutoyo, Avgeriou & Capiluppi**, "Deep Learning and Data Augmentation for Detecting Self-Admitted Technical Debt," arXiv:2410.15804 (BiLSTM for identification, BERT for categorization, with augmentation for rare classes).

### 7. Code context / comment+code fusion (RQ3)
- **Yonekura, Kashiwa, Lin, Fujiwara & Iida**, "Leveraging Context Information for Self-Admitted Technical Debt Detection" (CASTI), ICPC 2025 (DOI 10.1109/ICPC66645.2025.00018). BERT-based detector incorporating code context to reduce false positives (Java). The closest RQ3 precedent.
- **de Freitas Farias et al.**, "Identifying self-admitted technical debt through code comment analysis with a contextualized vocabulary," Information and Software Technology 121:106270, 2020.
- **Alhefdhi, Dam & Ghose**, "Towards automating self-admitted technical debt repayment," Information and Software Technology 167:107376, 2024. Models the comment–surrounding-code relationship.

### 8. Models
- **Feng et al.**, "CodeBERT: A Pre-Trained Model for Programming and Natural Languages," Findings of EMNLP 2020, pp. 1536–1547 (DOI 10.18653/v1/2020.findings-emnlp.139). Bimodal PL/NL encoder; 512-token limit; the workhorse fine-tuning baseline.
- **Guo et al.**, "GraphCodeBERT: Pre-training Code Representations with Data Flow," ICLR 2021. Adds data-flow structure.
- **Wang et al.**, "CodeT5: Identifier-aware Unified Pre-trained Encoder-Decoder Models," EMNLP 2021. Encoder-decoder for code understanding/generation.
- **StarCoder2** (Lozhkov, Li et al., arXiv:2402.19173, 2024) and **Qwen2.5-Coder** — open 7B-scale code LLMs; the descriptor authors named StarCoder/QwenCoder as candidates.
- **Hu et al.**, "LoRA: Low-Rank Adaptation of Large Language Models," ICLR 2022. Parameter-efficient fine-tuning; pair with 4-bit QLoRA for 7B models.
- **Flan-T5** (Chung et al., 2022) — instruction-tuned T5; used throughout Sheikhaei et al.

### 9. Methodology / reporting
- **Wohlin, Runeson, Höst, Ohlsson, Regnell & Wesslén**, *Experimentation in Software Engineering*, 2nd ed., Springer 2024 (DOI 10.1007/978-3-662-69306-3). Standard for study design and the four threats-to-validity categories (internal, external, construct, conclusion).
- **Kampenes, Dybå, Hannay & Sjøberg**, "A systematic review of effect size in software engineering experiments," IST 49(11–12):1073–1086, 2007. Effect-size interpretation conventions.
- Reporting conventions to adopt: **macro-F1 and per-class F1 (plus MCC)** under severe imbalance; **3–5 seeds with mean±std**; **McNemar's test or bootstrap confidence intervals** for classifier comparison.

---

## PART 3 — Execution-Plan Facts

### Venue & logistics (ACTION REQUIRED — original deadline missed)
- **ICSEA 2026 (Barcelona, Sep 27–Oct 1, 2026) deadlines from the official IARIA page:** Submission **Jun 26, 2026**; Notification Jul 26, 2026; Registration Aug 09, 2026; Camera-ready Aug 23, 2026. **The submission deadline has passed.** The team's believed "June 8" date was incorrect. Special-track deadlines "differ" per IARIA, so email **contact@iaria.org** to ask about any extension or late/special track before abandoning ICSEA.
- **ICSEA format & process:** Regular papers up to 6–10 pages (6 covered by registration; up to 4 extra pages at additional cost); PDF/DOC; IARIA/Xpert Publishing Services template; single accepted paper requires at least one full paid registration; published open-access in the ThinkMind Digital Library (ISSN 2308-4235, ISBN 978-1-68558-412-2); best papers invited to IARIA journals. IARIA's open-access model does not demand exclusive copyright, so posting an **arXiv preprint is compatible** (verify the final camera-ready copyright note).
- **Registration cost:** IARIA does **not** publish exact fees online — the fee table appears only inside the post-acceptance registration form. Anecdotal €500–€700 ranges are **unverified**; do not budget on them. Contact IARIA directly for the number. Registration is strictly per-paper.
- **Recommended alternative venues (in priority order):**
  1. **SANER 2027** (Richmond, VA; Mar 9–12, 2027) — research-track paper deadline ~Sept 21, 2026 (abstract) / ~Sept 2026 (paper); IEEE format, up to 12 pages (2 for references), double-anonymous, explicit AI4SE theme and open-science policy. **Best fit and realistic timeline.**
  2. **MSR 2027** (with ICSE 2027) — mining/dataset focus ideal for a dataset-baseline paper; deadline typically ~Oct 2026 (MSR 2026 was Oct 23, 2025).
  3. **TechDebt 2027** — the flagship TD venue (TechDebt 2026's cycle, Apr 12–13 Rio, is already closed); the most topically perfect home once the 2027 CfP opens.
  4. **EASE 2026** (Glasgow, Jun 9–12, 2026), **ESEM 2026**, **ICSME 2026**, **APSEC 2026**, **SEAA/Euromicro 2026**, **ICPC 2027** — verify current deadlines on se-deadlines.github.io and deadlines.sse.in.tum.de.
  5. **Next IARIA ICSEA (2027)** if the team wants to retain the original, lower-barrier venue.
  - Threshold to change this recommendation: if IARIA confirms a late track/extension with a workable date, ICSEA 2026 becomes viable again; otherwise default to SANER 2027 / MSR 2027.

### CppSATD practical details
- **Size/fields:** 531,367 comments, each with surrounding code context. Seven fields: `comment_id`, `commenttext`, `preceding_code`, `succeeding_code`, `file_id`, `projectname`, `annotation` (one of five SATD types or NON-SATD).
- **Human-verified core:** `manual_annotations.csv` = 35,098 manually annotated comments.
- **Class imbalance (per the task brief; verify against the CSV):** Design/Code 8,225; Requirement 3,913; Defect 438; Test 422; Documentation 46 — extreme minority classes drive RQ4.
- **Projects (5):** TensorFlow, React Native, Godot, Bitcoin, Swift.
- **Candidate-SATD construction:** ETF/HTF filtering produced 13,739 ETF + 5,234 HTF = 18,973 candidate SATD comments for manual annotation.
- **Zenodo DOI — CONFLICT TO RESOLVE:** arXiv v1 references list **10.5281/zenodo.15284981** (April 2025); the descriptor's own reference [22] and later sources cite **10.5281/zenodo.15562944** (May 2025). Treat **15562944 as the more current/canonical** version but open the Zenodo record and use its "latest version" DOI to be safe. **License: CC BY 4.0.** Replication package contains the full dataset, `manual_annotations.csv`, the annotation reference document (`Annotation_Reference_Document.pdf`), and the extraction code/patterns.

### Maldonado-62k (for optional RQ5)
- 62,275 comments from 10 Java projects (Ant, ArgoUML, Columba, EMF, Hibernate, JEdit, JFreeChart, JMeter, JRuby, SQuirrelSQL). Available today via the **Ren et al. (2019) reproduction package** and multiple public GitHub mirrors (e.g., the DebtFree repository). Confirm the exact copy and label version before use, since several lightly corrected variants circulate.

### Fine-tuning & compute
- **Encoder models (CodeBERT / CodeT5-base, ~125–220M params):** fine-tune comfortably on free Colab/Kaggle **T4 or P100 (12–16 GB)**. Max sequence length **512 tokens** (CodeBERT) — truncate or window the code context. Typical hyperparameters: batch 16–32, LR 2e-5 (AdamW), 3–5 epochs, linear warmup + decay. Training on ~35k examples runs on the order of tens of minutes to ~2 hours per configuration on a T4.
- **7B code LLMs (StarCoder2-7B, Qwen2.5-Coder-7B):** use **QLoRA** (4-bit quantization via `bitsandbytes`) + **LoRA** adapters (`peft`) on the university GPU server; a single 24 GB GPU is generally sufficient for QLoRA at 7B. HuggingFace stack: `transformers`, `peft`, `bitsandbytes`, `datasets`, `accelerate`.
- **Zero/few-shot prompting:** follow Sheikhaei et al.'s designs — include explicit SATD **category definitions and worked examples** in the prompt; few-shot beat zero-shot in their study. **Cost-free option:** run local models via **Ollama** or **vLLM** rather than paid APIs.

### Statistics & open science
- Report **mean ± std over 3–5 random seeds**; compare classifiers with **McNemar's test** (paired predictions) or **bootstrap confidence intervals**. Lead metrics: **macro-F1 and per-class F1**, plus **MCC**, given the severe imbalance (accuracy alone is misleading here).
- Archive code on **GitHub + Zenodo (mint a DOI)**; ship a replication package with preprocessing, training, and evaluation scripts, config files, fixed seeds, and a README, and add a **Data Availability** statement (SANER/MSR expect this).

### Paper structure (6-page empirical baseline)
Introduction → Background & Related Work → Dataset (CppSATD) → Study Design / Methodology (RQ1–RQ5, models, imbalance strategies, context conditions, metrics, seeds) → Results by RQ → Discussion → Threats to Validity (internal / external / construct / conclusion, per Wohlin et al.) → Conclusion & Future Work → Data Availability. For a tight page budget, lead with a strong RQ table, put full per-class results in a compact table, and reserve the extra-page budget for the RQ4 imbalance results, which are the paper's differentiator.

---

## Recommendations (staged, with thresholds)

1. **Immediately reset the venue plan (this week).** Email IARIA (contact@iaria.org) to confirm whether any ICSEA 2026 late/special track or extension exists. *Threshold:* if IARIA offers a workable date, keep ICSEA; otherwise commit to **SANER 2027** (target the ~Sept 2026 paper deadline) with **MSR 2027** as backup and **TechDebt 2027** as the topical ideal. This gives ~2 months of runway — comfortable for a baseline paper.
2. **Lock the dataset and re-verify novelty (week 1).** Download the Zenodo record, resolve the DOI to the latest version, and validate the per-class counts against `manual_annotations.csv`. Simultaneously re-run Google Scholar/Semantic Scholar "cited by" on arXiv:2505.01136 and a GitHub search for "CppSATD." *Threshold:* if any new work reports a CppSATD detection baseline, pivot the framing to a **context-ablation + imbalance study** (RQ3+RQ4), which would remain novel even under a partial scoop.
3. **Build baselines bottom-up (weeks 1–4).** Start with MAT (unsupervised, zero-cost) and a TF-IDF + logistic-regression/XGBoost baseline, then CodeBERT fine-tuning on free GPUs (RQ1, RQ2), then the context condition (RQ3) and imbalance strategies (RQ4). Only escalate to QLoRA 7B models on the university server once the encoder pipeline is stable.
4. **Adopt the Sheikhaei et al. protocol explicitly** for comparability: same task split logic, macro-F1/per-class F1 reporting, and a comment-only vs comment+context contrast. Cite the CNN (Ren et al.) and MAT (Guo et al.) as the non-LLM references.
5. **Treat RQ5 as a genuine stretch goal.** Only attempt Java→C++ transfer after RQ1–RQ4 are written up; it is the highest-risk, highest-novelty component.

---

## Caveats (unverified or ambiguous items — verify before relying)
- **IARIA/ICSEA registration fee:** not publicly documented; the €500–€700 range is anecdotal and unconfirmed. Get the figure from the registration form or IARIA directly.
- **CppSATD Zenodo DOI:** two DOIs (15284981 vs 15562944) appear; confirm the canonical latest version on Zenodo.
- **Sheikhaei et al. best F1 = 0.839:** corroborated by a citing paper rather than quoted directly from the results table; confirm against the paper.
- **"Yu et al. 2023 GAN-based EMSE" SATD paper:** could not be verified — do not cite without direct confirmation. Verified GAN-adjacent oversampling work is Zhu et al., "SCGRU," JSS 195:111514, 2023.
- **CppSATD per-class counts and the SATD subtotal (~13,044–13,069):** taken from the task brief; validate against the actual CSV, since the descriptor's tables should be the ground truth.
- **Alternative-venue deadlines (SANER 2027, MSR 2027, EASE/ESEM/ICSME/APSEC/SEAA 2026):** dates shift year to year; re-verify on se-deadlines.github.io and each conference's CfP before committing.
- **Citation-index lag:** only ~2 works citing CppSATD are indexed; a very recent scoop could exist but be unindexed. Re-check right before submission.