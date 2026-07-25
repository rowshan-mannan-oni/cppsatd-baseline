"""Split generation. Run ONCE at W0, then never again (§6 rule 4).

Owner: Rowshan. Blocking for both teammates.

Emits committed JSON row-id lists to data/splits/:
  t1_strat_{train,val,test}.json    70/15/15 stratified on binary label, 35,098 rows
  t1b_strat_{train,val,test}.json   70/15/15 stratified, 18,973 candidates
  t2_folds.json                     stratified 10-fold on 13,044 SATD rows, 5-class
  lopo_{project}.json               five leave-one-project-out configurations

Two hard requirements:
  1. DEDUP-AWARE. Splits are not frozen until data/DEDUP_REPORT.md exists. If exact
     duplicates exceed 5%, every duplicate group must land entirely on one side of
     every split. A comment leaking across train/test silently inflates all six weeks
     of results (risk R1).
  2. Every T2 fold must contain >=1 Documentation example (46 examples / 10 folds =>
     4-5 per fold). Record per-fold class counts inside t2_folds.json. If any fold has
     zero, re-stratify.

If a split ever has to change it gets a NEW NAME and every affected run is re-executed.
"""

SEEDS = (13, 42, 1337)


def main():
    raise NotImplementedError


if __name__ == "__main__":
    main()
