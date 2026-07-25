"""Non-neural baselines B0-B3.

Owner: Rowshan. Week 1. All results written through registry.py.

  B0  ETF/HTF keyword patterns (21 ETF + 656 HTF)
      Extract the patterns from the CppSATD replication package -- do NOT re-derive
      them from PENTACET. B0 on the full manual set also produces the §3.1
      construction-ceiling confusion matrix, which is the paper's Table 1:
          expected roughly TP=13,044  FP=5,929  FN=25  TN=16,100
                           P~=0.687   R~=0.998  F1~=0.815
      Verify these; do not assume them. Recall ~1.0 is an artifact of how the dataset
      was built, not a property of keyword matching.
  B1  MAT tag matching on TODO/FIXME/XXX/HACK. Strongest unsupervised reference in the
      Java literature; report it because it is free and reviewers ask for it.
  B2  TF-IDF + LinearSVC. Word 1-2 grams, plus char 3-5 grams as a second feature set,
      class_weight='balanced'.
  B3  TF-IDF + CHI(top 10%) + XGBoost. Mirrors Chen et al. 2022 for a like-for-like
      classical reference (their Java three-class MacroF ~= 55.77%).

B2/B3 on 3 seeds. All four on T1, T1b, T2, plus leave-one-project-out.
"""


def b0_keyword(*args, **kwargs):
    raise NotImplementedError


def b1_mat(*args, **kwargs):
    raise NotImplementedError


def b2_tfidf_svc(*args, **kwargs):
    raise NotImplementedError


def b3_tfidf_chi_xgboost(*args, **kwargs):
    raise NotImplementedError
