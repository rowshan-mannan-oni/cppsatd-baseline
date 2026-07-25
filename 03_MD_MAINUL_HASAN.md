# Personal Plan — MD Mainul Hasan (210042173)

**Role:** RQ3 code-context owner (incl. the directional asymmetry result) · Large-LLM track (QLoRA + in-context learning) · Sheikhaei protocol fidelity · Related Work & Discussion
**Assumed load:** ~20 h/week (correct this at the first Sunday sync)
**Read [00_GLOBAL_PLAN.md](00_GLOBAL_PLAN.md) first.** Its §4 context matrix is your core experiment.

---

## Why you own what you own

Your reading was the LLM and context side: Sheikhaei et al. (the template), CASTI, LoRA, EDA, Du et al., Sutoyo et al., de Freitas Farias. Two of those — **Sheikhaei and CASTI — are the only papers anyone has written that bear directly on RQ3**, and they appear to *disagree*. Reconciling them is your contribution, and it is the paper's most original result.

**You own the paper's most quotable finding.** Sheikhaei et al. found context helps only the largest models and that full method bodies *degrade* smaller ones. CASTI found precision peaked at **one line** of context while F1 peaked at the **full relevant block** — non-monotonic. The reconciliation, which nobody has stated: **Sheikhaei fed context *quantity* (whole method bodies), CASTI fed context *precision* (a scoped snippet).** That distinction is testable on CppSATD, and it is yours to test.

And there is something neither of them could do. CppSATD ships `preceding_code` and `succeeding_code` as **separate fields**. Sheikhaei used file path / method signature / method body; CASTI used one SoCCMiner block. **Nobody has ever measured whether SATD comments are explained by the code *before* them or the code *after* them.** That is contribution C3 in the global plan, it is genuinely new, and it is the single most likely sentence from this paper to get quoted.

---

## W0 · Sat 25 Jul – Sun 2 Aug — Protocol fidelity and context tooling

Rowshan is on the dataset, Hamim on the harness. Your W0 is analysis and design — the cheapest week to get the experiment right, and the most expensive place to get it wrong.

1. **Extract Sheikhaei et al.'s protocol into a checklist.** `docs/SHEIKHAEI_PROTOCOL.md`, covering: exact task definitions, cross-project validation for identification vs 10-fold for classification, three seeds, epoch-8-by-default checkpointing, metric definitions, context recipe design, ICL prompt structure. **Verify their headline numbers against the actual results tables** — F1 ≈ 0.839 (identification) and 0.668 accuracy (ensemble classification) come partly from a citing paper, not the source. If a number does not appear in their tables, it does not go in our paper.

2. **Write the CASTI-vs-Sheikhaei reconciliation as a design document,** ~1 page. Two conflicting findings, the quantity-vs-precision hypothesis, and how our C0–C4 sweep plus C2p/C2s discriminates between them. This becomes the RQ3 motivation paragraph and it will be much better written now than under deadline pressure in W5.

3. **Build `src/context.py`** — assembles all seven context conditions from `preceding_code` / `succeeding_code`:
   ```
   C0  comment only
   C1  comment + 1 line before  + 1 line after
   C2  comment + 4 before  + 4 after
   C3  comment + 16 before + 16 after
   C4  comment + full preceding + full succeeding
   C2p comment + 4 before  (preceding only)   <- directional
   C2s comment + 4 after   (succeeding only)  <- directional
   ```
   Format as `comment [SEP] code`, following CASTI. **Truncation is the subtle part:** with 512 tokens and a long comment, naive right-truncation silently deletes all the succeeding code and turns C4 into C2p without telling you. Implement **symmetric budgeting** — allocate the comment its full length, then split the remainder evenly between the two directions — and **log the realised token budget per example.** If C4 is truncating 80% of examples down to C2-equivalent, your directional result is an artifact and you need to know that in W3, not W6.

4. **Get Rowshan's `data/SCHEMA.md` token-length distributions** for both code fields. That distribution tells you how much of C4 survives 512 tokens at all, and whether C3/C4 are even distinguishable on this dataset. Ask him for it explicitly by **Fri 31 July**.

5. **Get the 7B model pulled and smoke-tested early** — this is the item most likely to eat a week if left to W5. Verify the GPU server can load **Qwen-Coder 7B in 4-bit** (`bitsandbytes`) and run one forward pass. `Qwen2.5-Coder-7B-Instruct` is the concrete target; **check whether a newer Qwen-Coder 7B-class release supersedes it and pin whichever you use.** The descriptor authors named "StarCoder or QwenCoder," so a Qwen choice is directly defensible.

> **Your G0:** protocol checklist written, headline numbers verified against source tables · reconciliation design doc drafted · `context.py` built with symmetric budgeting and budget logging · 7B model loads in 4-bit on the server.

---

## W1 · Mon 3 – Sun 9 Aug — Context validation and the ICL prompt

- **Validate `context.py` on real data** once Rowshan's splits land. Report, for each of C0–C4/C2p/C2s: mean realised tokens, % of examples truncated, and % where a direction was fully lost to truncation. Write `runs/CONTEXT_BUDGET.md`. **This file is what stops a reviewer from dismantling RQ3.**
- **Hand-read 30 examples across the conditions.** Does the assembled context look like something a human would use to judge the comment? CASTI's central lesson was that **37.8% of its "false positives" were actually dataset labelling errors**, discovered only by reading. Thirty examples now will teach you more about this dataset than any metric.
- **Design the ICL prompts** (`prompts/`) following Sheikhaei: zero-shot, and few-shot **with explicit category definitions** — few-shot with definitions beat zero-shot and even some smaller fine-tuned models in their study. Source the definitions from CppSATD's own `Annotation_Reference_Document.pdf`, not paraphrased from memory, so the model is judged against the same rubric the human annotators used.
- **Queue M4 (Flan-T5-base)** on T1/T1b/T2 at C0, 3 seeds. Coordinate priority prefixes with Hamim so you are not both flooding `p0_`.

> **Your G1:** context budget report written · 30 examples hand-read with notes · ICL prompts drafted from the official reference document · M4 queued.

---

## W2 · Mon 10 – Sun 16 Aug — Related Work, while Hamim owns the GPU

Hamim needs the card for RQ1/RQ2. Write.

- **Related Work, ML/LLM/context half** — Ren's CNN → Santos's LSTM → Chen's XGBoost → CodeBERT/CodeT5 → Sheikhaei → CASTI → Du et al. Agree the seam with Rowshan, who writes the foundational half (Potdar → Maldonado → PENTACET → CppSATD), so you do not both write the same paragraph.
- **Write the RQ3 motivation section in full,** built on the reconciliation doc. Use de Freitas Farias to give the narrative a clean three-step progression: **no context → linguistic context** (word combinations inside a comment) **→ code context** (the surrounding source). That framing makes the related work read as an argument rather than a list, and it is a cheap, real improvement to the paper's quality.
- **Do not let M5/M6 slide.** Get the QLoRA fine-tuning script (`src/train_qlora.py`) written and smoke-tested on 500 examples this week, even though the real runs are W5. LoRA config to start: `r=16`, `α=32`, dropout 0.05, targeting **query and value projections** — Hu et al. found adapting q and v jointly beat concentrating the same budget on one matrix.
- **Plan two LoRA ranks, not one.** LoRA's own paper carries a footnote warning that a small rank may under-adapt when the downstream task is in a **different language from pretraining** — which is precisely our situation, since neither CodeBERT, CodeT5, nor most code LLMs were pretrained on much C++. Test `r=16` and `r=64` so rank is not an unexamined confound.

> **Your G2:** Related Work half drafted · RQ3 motivation section drafted · `train_qlora.py` smoke-tested.

---

## W3 · Mon 17 – Sun 23 Aug — RQ3. Your week on the GPU.

You own the card. Queue everything Monday.

**Runs:**
- M2 (CodeBERT) and M3 (CodeT5) × **C0, C1, C2, C3, C4** × T1b and T2 × 3 seeds → 60 runs
- M2 and M3 × **C2p, C2s** × T1b and T2 × 3 seeds → 24 runs (**the directional probe**)
- M4 (Flan-T5-base) × C0 and C4 × T1b and T2 × 3 seeds → 12 runs (the model-size threshold claim)

Take Hamim's G2 handover note on which of M2/M3 is stronger and sweep that one first, so a compute shortfall costs you the weaker model rather than the whole result.

**Three things to look for, not just collect:**

1. **Is the curve non-monotonic?** CASTI says precision peaks at 1 line while F1 peaks at the full block. If C1 has the best precision and C4 the best F1, you have replicated a Java finding on C++ — a solid, clean result.
2. **Does C4 degrade the smaller models?** Sheikhaei found the full method body hurt every smaller model. M2/M3 are small. A C4 < C0 result **confirms** them and is a finding, not a bug.
3. **C2p vs C2s — the one nobody has measured.** Any reliable asymmetry is novel. If succeeding code wins, the story is that developers write the admission *then* the offending code. If preceding wins, the comment annotates code already written. **Either direction is publishable, and a null result is also publishable** provided the CIs are tight enough to support the claim. Report effect sizes, not just significance — and check `CONTEXT_BUDGET.md` before believing any asymmetry, in case truncation manufactured it.

> **Your G3:** **RQ3 answered,** including the directional result · budget report cross-checked against the finding · confusion matrices for the best and worst context conditions.

---

## W4 · Mon 24 – Sun 30 Aug — Support RQ4, write RQ3 results

Hamim owns the card for RQ4. You write, and you supply him one thing.

- **Build the I5 local-LLM paraphrase pipeline** for Hamim — you have the Qwen setup running, he does not. Reuse Sutoyo et al.'s AugGPT prompt design (explicit context + developer-persona prompt, training-split only, per-class multipliers toward the majority class size), but **run it locally**. Say this in the paper: theirs depended on a paid, non-reproducible proprietary API; ours is free, local, and reproducible. That is a real methodological improvement and a cheap credibility win.
- **Write the Results (RQ3) subsection** and the **RQ3 half of the Discussion** — including the Sheikhaei-vs-CASTI reconciliation verdict, now with our own evidence behind it.
- Help Hamim with the augmentation **label-noise inspection** — 50 samples, hand-checked. You have read EDA and know WordNet has nothing to offer for `nullptr`, `mutex_`, or `SIGSEGV`.

> **Your G4:** I5 pipeline delivered to Hamim · RQ3 Results and Discussion drafted · noise inspection co-signed.

---

## W5 · Mon 31 Aug – Sun 6 Sep — The 7B track, then stop on time

**This week has a hard stop.** M5/M6 are stretch. C1–C5 stand without them.

- **M5 — QLoRA fine-tune.** Qwen-Coder 7B, 4-bit, `r=16` and `r=64`, on T1b and T2, best context condition from W3, 3 seeds. Roughly 12–18 runs.
- **M6 — ICL.** Zero-shot and few-shot-with-definitions on T1b and T2. No training, so it is cheap; run it first as insurance in case M5 does not converge in time. Sheikhaei found zero-shot 6.4–9.2% worse than fine-tuning, while few-shot with category descriptions beat zero-shot and even some smaller fine-tuned models — see whether that ordering holds on C++.
- **Hard stop: Wednesday 2 September.** If M5 is not producing registry rows by then, **cut it** and write instead. This is risk R5 and cutting is the correct move, not a failure. A complete paper without a 7B row beats an incomplete paper with one.
- **Deliver all your sections to Rowshan by Wed 2 Sep.** He integrates from Wednesday and cannot start on Sunday.

> **Your G5:** M5/M6 done or formally cut on Wed 2 Sep · all your sections delivered to Rowshan by Wed 2 Sep.

---

## W6 · Mon 7 – Sun 13 Sep — Review

- Cross-review Hamim's RQ4 sections and Rowshan's Dataset + Study Design. **Check specifically that §3.1's construction-ceiling argument is intact and not softened** — you have read Sheikhaei and CASTI closely enough to know how a reviewer will attack it.
- **Protocol-fidelity audit:** walk your W0 Sheikhaei checklist against the finished paper. Where we deviated from the template, is the deviation stated and justified? Unstated deviation from a paper you claim to follow is an easy reviewer criticism.
- **Citation audit on your half.** Every number traced to a table in the primary source. This is where the unverifiable "Yu et al. 2023 GAN-based EMSE" citation in `Proposal.md` gets caught if it slipped in — it is removed; the verified GAN-adjacent alternative is Zhu et al., "SCGRU", JSS 195:111514, 2023.
- Fix what the supervisor and mock review raise in your sections.

> **Your G6:** cross-review done · protocol-fidelity audit written · your citations verified against primary sources.

---

## W7–W8 · Mon 14 – Fri 25 Sep — Polish and support

- Tighten the Discussion. This is the section reviewers read to decide whether the authors *understood* their results, and it is where a good paper separates from a competent one.
- Verify `prompts/` and the context-assembly code are in the artifact — RQ3 is unreproducible without exact prompts and exact truncation logic.
- Support Rowshan on the anonymity scrub and the reference audit.
- Available Mon 21 – Fri 25 Sep for last-minute checks.

---

## Your risk list

| Risk | Your response |
|---|---|
| **Truncation manufactures a fake directional result** | Symmetric token budgeting + per-example budget logging from W0. Cross-check `CONTEXT_BUDGET.md` before believing any asymmetry. This is the single biggest threat to your headline finding |
| **C4 is indistinguishable from C3 after truncation** | Get Rowshan's token-length distributions by Fri 31 July. If full context rarely exceeds 16 lines, drop C3 or C4 and say why |
| **M5 (7B QLoRA) eats W5** | Hard stop Wed 2 Sep. Cut and write. Run M6 (ICL, no training) first as insurance |
| **7B does not fit or converge on the server** | Smoke-test in W0, not W5. `r=16`, 4-bit, gradient checkpointing, batch 1 + accumulation. If it still fails, M6 alone satisfies the LLM angle |
| **RQ3 comes out null** | A null with tight CIs is a real result, and it *contradicts* CASTI on a new language — which is interesting. Report effect sizes, not just p-values |
| **Sheikhaei's numbers do not appear in their tables** | Then they do not go in our paper. Verify in W0, and say "as reported by X citing Y" if that is the actual provenance |
| **GPU contention with Hamim** | Use `queue/` + priority prefixes. Never launch a job by hand on a shared card |
| **Related Work becomes a list instead of an argument** | Use the no-context → linguistic-context → code-context progression. It is the frame that makes your half read as a case for RQ3 |
