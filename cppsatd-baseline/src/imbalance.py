"""Imbalance strategies I0-I5 for T2 (the 179:1 skew).

Owner: Hamim. Week 4.

  I0  plain cross-entropy                      control
  I1  inverse-frequency class weighting        CASTI's cheap baseline
  I2  focal loss, gamma swept over {0.5,2,5}, alpha per-class
  I3  EDA, class-conditional on Defect/Test/Documentation
  I4  SMOTE over CodeBERT [CLS] embeddings
  I5  local-LLM paraphrase augmentation (Qwen-Coder)

Predictions to state in the paper BEFORE running, so either outcome is informative:
  - I3: Wei & Zou predict little gain on pretrained models.
  - I4: 46 anchors is near SMOTE's documented failure regime.
  - I5: replaces Sutoyo et al.'s paid, non-reproducible AugGPT -- the methodological
        improvement is the point, independent of whether the numbers move.

MANDATORY before any I3/I5 number is believed: hand-inspect 50 random augmented C++
comments and report the observed label-noise rate. Chen et al. found 3.4-8.7% of
EDA samples carried wrong labels, and WordNet has no synonyms for `nullptr`, `mutex_`,
or `SIGSEGV`. Noise >10% -> risk R7 fires: report the rate and discount the gain.
"""

STRATEGIES = ("I0", "I1", "I2", "I3", "I4", "I5")
FOCAL_GAMMAS = (0.5, 2.0, 5.0)
AUGMENTATION_AUDIT_SAMPLE = 50
