# Progress — MD Mainul Hasan (210042173)

**Plan:** [03_MD_MAINUL_HASAN.md](../03_MD_MAINUL_HASAN.md) · **Updated:** Sat 25 Jul 2026
**Current week:** W0 (Sat 25 Jul – Sun 2 Aug)
**W0 items complete: 0 / 5** · **Gates passed: 0 / 7**

> **Your W0 is analysis and design — the cheapest week to get the experiment right and
> the most expensive place to get it wrong.** Three of your five items need no data and
> no GPU, so nothing is stopping you today.

---

## Status

Not started. Two of five items depend on other people; the other three are yours alone
and can begin immediately.

You own contribution **C3 — the directional context result** (`preceding_code` vs
`succeeding_code`), which nobody has ever measured and which is the paper's most
quotable finding.

---

## W0 checklist

| # | Item | Deliverable | Status |
|---|---|---|---|
| 1 | Sheikhaei protocol checklist, headline numbers verified against source tables | `docs/SHEIKHAEI_PROTOCOL.md` | ⬜ not started — **needs no data** |
| 2 | CASTI-vs-Sheikhaei reconciliation design doc (~1 page) | design doc | ⬜ not started — **needs no data** |
| 3 | Context assembly, 7 conditions, symmetric budgeting + budget logging | `src/context.py` | ⬜ **file does not exist** — see below |
| 4 | Token-length distributions for both code fields | from Rowshan's `SCHEMA.md` | ⬜ blocked — **ask him, due Fri 31 Jul** |
| 5 | Qwen-Coder 7B loads in 4-bit, one forward pass | smoke test | 🟡 dependencies ready, **model not pulled**, server unverified |

### ⚠️ Item 3 — layout discrepancy to settle now

Your plan assigns context assembly to **`src/context.py`**. The scaffolded repo currently
puts the context conditions inside **`src/data.py`** (`assemble()`, with
`CONTEXT_CONDITIONS` listing all seven). Both cannot be the home for it.

**Recommendation: create `src/context.py` as your plan says** and have `data.py` call
into it. RQ3 is a whole workstream with truncation budgeting, per-example budget logging,
and seven conditions — it earns its own module, and `data.py` is Rowshan/Hamim's file
while `context.py` is unambiguously yours. Agree it with Hamim before either of you
writes real code, so you are not editing the same file all of W3.

### Item 5 detail — what is ready

The conda env **`cppsatd`** has everything the 7B track needs, verified:
**bitsandbytes 0.45.0** (imports clean on Windows), **peft 0.14.0**, torch 2.6.0+cu126,
transformers 4.48.0.

Not done: `Qwen2.5-Coder-7B-Instruct` is not pulled, and no 4-bit load has been attempted.
Your plan says to **check whether a newer Qwen-Coder 7B-class release supersedes it and
pin whichever you use** — do that before pulling weights.

⚠️ **The local machine cannot host this.** It is an 8 GB RTX 4070 laptop card; the 7B
track hard-requires the 24 GB server. Local is smoke-test only. **Getting server access
verified is your real item 5**, and it is the thing most likely to eat a week if left to W5.

---

## Blocked by

| Dependency | Owner | For | Status |
|---|---|---|---|
| `SCHEMA.md` **token-length distributions** for `preceding_code`/`succeeding_code` | **Rowshan** | truncation design; whether C3 and C4 are even distinguishable | ⬜ **ask explicitly, due Fri 31 Jul** |
| Frozen splits | Rowshan | W1 context validation on real data | ⬜ pending |
| Training harness + `queue/` | Hamim | queueing M4 in W1 | ⬜ pending |
| University GPU server access | — | the entire 7B track | ⬜ unverified |

**Items 1, 2, and 3 need none of the above.** Start there.

`Annotation_Reference_Document.pdf` (195 KB) **is already on disk** in
`cppsatd-baseline/data/raw/`. That is the source for your W1 ICL category definitions —
your plan requires sourcing them from the official document rather than paraphrasing from
memory, so the model is judged against the same rubric the human annotators used. You can
read it today.

## Blocking

| Who | Waiting on | When |
|---|---|---|
| **Hamim** | the I5 local-LLM paraphrase pipeline — he does not have a Qwen setup, you do | W4 (Mon 24 Aug) |
| Rowshan | Related Work seam agreement, so you do not both write the same paragraph | before W2 |

---

## Gates

| Gate | Due | Status |
|---|---|---|
| G0 — protocol checklist, reconciliation doc, `context.py` with budget logging, 7B loads in 4-bit | Sun 2 Aug | ⬜ |
| G1 — `CONTEXT_BUDGET.md` written; 30 examples hand-read; ICL prompts drafted; M4 queued | Sun 9 Aug | ⬜ |
| G2 — Related Work half + RQ3 motivation drafted; `train_qlora.py` smoke-tested | Sun 16 Aug | ⬜ |
| G3 — **RQ3 answered, including the directional result**; budget report cross-checked | Sun 23 Aug | ⬜ |
| G4 — I5 pipeline delivered to Hamim; RQ3 Results + Discussion drafted; noise inspection co-signed | Sun 30 Aug | ⬜ |
| G5 — M5/M6 done or **formally cut Wed 2 Sep**; sections to Rowshan Wed 2 Sep | Sun 6 Sep | ⬜ |
| G6 — cross-review; protocol-fidelity audit; citations verified against primary sources | Sun 13 Sep | ⬜ |

---

## Log

**Sat 25 Jul 2026**
- Conda env `cppsatd` verified with the full 7B stack (bitsandbytes, peft, torch cu126).
- `Annotation_Reference_Document.pdf` acquired and available for the ICL definitions.
- Context conditions currently scaffolded inside `src/data.py`; `src/context.py` not yet
  created — **discrepancy flagged above, decide with Hamim.**
