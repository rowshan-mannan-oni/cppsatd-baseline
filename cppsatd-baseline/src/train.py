"""Single training entrypoint for B4 and M1-M4.

Owner: Hamim. Week 0. Consumed by scripts/runner.py, never invoked by hand for a
reported run (a hand-invoked run tends not to reach the registry).

    python -m src.train --config configs/m2_t1b_c0_s42.yaml

Roster (§3.3):
  B4  CNN over word embeddings   -- pre-LLM DL reference
  M1  BERT-base                  -- isolates the effect of code pretraining
  M2  CodeBERT                   -- primary
  M3  CodeT5-base                -- primary
  M4  Flan-T5-base               -- Sheikhaei et al. comparability

Neither CodeBERT nor CodeT5 saw C++ in pretraining. M1 exists precisely to measure what
code pretraining buys on a language the code models never saw; that comparison is a
result, not filler, and it is named as an explicit construct threat in the paper.

On an 8 GB card (risk R9 fallback): batch 8 + gradient accumulation.
"""


def main():
    raise NotImplementedError


if __name__ == "__main__":
    main()
