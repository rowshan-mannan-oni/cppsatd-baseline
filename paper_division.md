Here are your research questions, written formally as they would appear in the paper:

---

## Research Questions

**RQ1 (Detection):** *How accurately can machine-learning and LLM-based models distinguish SATD comments from non-SATD comments in C++ source code?*

This is the binary classification task: given a code comment from the CppSATD dataset, the model must determine whether it constitutes self-admitted technical debt (SATD) or not (NON-SATD). Performance is compared against a keyword/pattern-based baseline (ETF/HTF patterns, MAT) and classical machine-learning baselines (TF-IDF + SVM/XGBoost).

---

**RQ2 (Classification):** *How accurately can machine-learning and LLM-based models classify a given SATD comment into the correct debt type?*

This is the multiclass task: assigning each SATD comment to one of the five debt categories defined in CppSATD — Design/Code, Requirement, Defect, Test, or Documentation.

---

**RQ3 (Role of Code Context):** *Does incorporating the surrounding source code (preceding and succeeding code) improve SATD detection and classification performance compared to using the comment text alone?*

This is an ablation study exploiting CppSATD's unique feature — each comment ships with its surrounding code. Two input variants are compared: (a) comment-only and (b) comment + code context. While a positive effect of context has been observed on Java (Sheikhaei et al. 2024; Yonekura et al. 2025), this question has never been answered for C++.

---

**RQ4 (Class Imbalance):** *Which class-imbalance mitigation strategies most effectively improve classification performance on the minority SATD classes?*

Given the extreme imbalance in CppSATD (Design/Code: 8,225 instances vs. Documentation: only 46), this question compares strategies — class weighting, oversampling/undersampling (e.g., SMOTE), data augmentation, focal loss, and few-shot prompting — evaluated by per-class F1 and macro-F1.

---

**RQ5 (Cross-Language Transfer — optional/stretch):** *To what extent does a model trained on Java SATD data (Maldonado-62k) retain its detection and classification performance when applied to C++ (CppSATD), and how large is the performance gap relative to a model trained natively on C++?*

This quantifies cross-language generalization of SATD models. Either outcome is informative: strong transfer suggests SATD knowledge generalizes across languages; weak transfer justifies the need for language-specific datasets like CppSATD.

---

## Scope Note

RQ1–RQ4 form the complete, self-contained core of the paper. RQ5 is a stretch goal to attempt only after the core is written up, as it carries the highest risk but also the highest independent novelty.

---

## Reading Division

### 👤 Oni — Foundation + Dataset (7 papers)
These are the "what is SATD and where did it come from" papers. Since you're leading, you should own the core foundation.

**Must Read:**

**1. Potdar & Shihab (ICSME 2014)**
The very first SATD paper. Explains where TODO/FIXME patterns came from. Short and foundational.

**2. Maldonado & Shihab (MTD 2015)**
Introduced the 5 SATD types (Design, Defect, Documentation, Requirement, Test) — the same types your dataset uses.

**3. Maldonado, Shihab & Tsantalis (IEEE TSE 2017)**
Introduced the Maldonado-62k Java dataset that you'll use for RQ5 (cross-language transfer). Critical reference.

**4. Pham, Sridharan, Esposito & Lenarduzzi (IEEE Data Descriptions 2025)**
The CppSATD dataset paper itself. Everyone should skim this but Oni should own it deeply.

**5. Sridharan, Rantala & Mäntylä — PENTACET (MSR 2023)**
Source of the keyword patterns used to build CppSATD. Needed to understand the baseline keyword detector.

**6. Wohlin et al. — Experimentation in Software Engineering (2nd ed., 2024)**
The methodology bible. Needed for writing Threats to Validity section properly.

**7. Sutoyo & Capiluppi — SATDAUG (MSR 2024)**
Augmented/balanced dataset — directly relevant to RQ4 (imbalance).

---

### 👤 Hamim — ML/DL Models + Class Imbalance (8 papers)
Hamim handles the technical model side and the imbalance problem (RQ1, RQ2, RQ4).

**Must Read:**

**1. Ren et al. — CNN-based SATD (ACM TOSEM 2019)**
The strongest pre-LLM baseline. You need to beat this. Has a reproduction package too.

**2. Santos, Júnior & de Mendonça Neto — LSTM (ITNG 2020)**
LSTM + Word2Vec baseline. Quick read, important for related work.

**3. Chen et al. — XGBoost Multiclass (IEEE Transactions on Reliability 2022)**
Multiclass XGBoost on Java — mirrors what you'll build as a classical baseline.

**4. Feng et al. — CodeBERT (Findings of EMNLP 2020)**
The main model you'll fine-tune. Read this carefully — understand the 512-token limit and how it handles code+text.

**5. Wang et al. — CodeT5 (EMNLP 2021)**
Second main encoder-decoder model you'll fine-tune.

**6. Sridharan, Mäntylä, Rantala & Claes — Data Balancing (MSR 2021)**
SATD-specific balancing using SMOTE + RF/XGB. Directly answers RQ4.

**7. Chawla et al. — SMOTE (JAIR 2002)**
The oversampling technique you'll implement for RQ4. Short and classic.

**8. Lin et al. — Focal Loss (ICCV 2017)**
Focal loss for imbalanced classification — another RQ4 strategy.

---

### 👤 Mainul — LLMs + Code Context (7 papers)
Mainul handles the LLM side and the code context question (RQ3, and the LLM part of RQ1/RQ2).

**Must Read:**

**1. Sheikhaei, Tian, Wang & Xu (EMSE 2024) ⭐ MOST IMPORTANT**
This is your primary template paper. Read every single section carefully — their exact setup, models (BERT, CodeBERT, Flan-T5 variants), metrics, and results are what you replicate on C++. Best F1 ≈ 0.839 for identification. This is the paper your whole study is compared against.

**2. Yonekura et al. — CASTI (ICPC 2025)**
Used code context in CodeBERT to reduce false positives on Java. Directly motivates your RQ3. The Java version of what you're doing for C++.

**3. Hu et al. — LoRA (ICLR 2022)**
Parameter-efficient fine-tuning. You'll need this for the larger models (StarCoder, QwenCoder) when compute is limited.

**4. Wei & Zou — EDA Data Augmentation (EMNLP-IJCNLP 2019)**
Easy text augmentation techniques for boosting minority class performance (RQ4 support).

**5. Du et al. — GPT-3.5 for SATD Multiclass (2025)**
Fine-tunes GPT-3.5 for SATD on Java. Closest methodological neighbor to your LLM experiments.

**6. Sutoyo, Avgeriou & Capiluppi — Deep Learning + Augmentation (arXiv:2410.15804)**
BiLSTM + BERT with augmentation for rare classes. Directly relevant to both RQ3 and RQ4.

**7. de Freitas Farias et al. — Contextualized Vocabulary (IST 2020)**
Comment + code context fusion for SATD identification. Background for RQ3.

---

## Summary Table

| Paper | Who Reads | Why |
|---|---|---|
| Potdar & Shihab 2014 | Oni | SATD origin |
| Maldonado & Shihab 2015 | Oni | 5 SATD types |
| Maldonado et al. TSE 2017 | Oni | Maldonado-62k dataset (RQ5) |
| CppSATD descriptor 2025 | Oni | Your dataset |
| PENTACET 2023 | Oni | Keyword patterns |
| Wohlin et al. 2024 | Oni | Methodology/threats |
| SATDAUG 2024 | Oni | RQ4 imbalance |
| Ren et al. CNN 2019 | Hamim | Baseline to beat |
| Santos et al. LSTM 2020 | Hamim | Baseline |
| Chen et al. XGBoost 2022 | Hamim | Multiclass baseline |
| CodeBERT 2020 | Hamim | Main model |
| CodeT5 2021 | Hamim | Main model |
| Data Balancing MSR 2021 | Hamim | RQ4 |
| SMOTE 2002 | Hamim | RQ4 |
| Focal Loss 2017 | Hamim | RQ4 |
| Sheikhaei et al. 2024 ⭐ | Mainul | Primary template |
| CASTI ICPC 2025 | Mainul | RQ3 Java precedent |
| LoRA 2022 | Mainul | Efficient fine-tuning |
| EDA Augmentation 2019 | Mainul | RQ4 support |
| Du et al. GPT-3.5 2025 | Mainul | LLM neighbor |
| Sutoyo et al. DL+Aug | Mainul | RQ3+RQ4 |
| de Freitas Farias 2020 | Mainul | RQ3 background |

---

## Practical Reading Tips

**Read in this order within your group:**
- Start with your shortest/oldest papers first to build context
- Read Sheikhaei et al. as a group together if possible — it's everyone's template
- Each person writes a **one-page summary** of each paper covering: what they did, what dataset, what results, and how it relates to your research

**Timeline suggestion:**
- Week 1 → Complete all readings
- Week 2 → Share summaries with each other
- Week 3 → Start building the data pipeline