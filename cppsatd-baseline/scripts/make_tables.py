"""runs/results.csv -> paper/tables/*.tex  (§6 rule 1).

Owners: Rowshan (what the paper needs) + Hamim (registry schema). Week 4.

No number reaches the paper by hand. paper/tables/ is generated output and is never
hand-edited; main.tex only ever \\input{} it. Transcription is the most common source of
wrong numbers in student papers and it is entirely avoidable.

Tables to emit:
  table1_keyword_ceiling.tex   §3.1 construction ceiling: ETF/HTF confusion matrices on
                               the 35,098-row manual set and the 18,973 candidates
  table2_baselines.tex         B0-B4 on T1 / T1b / T2
  table3_encoders.tex          M1-M4 at C0, mean +- std over seeds {13,42,1337}
  table4_context.tex           M2/M3 x C0-C4 + C2p/C2s -- includes the directional result
  table5_imbalance.tex         I0-I5 on M2/M3 for T2, with bootstrap 95% CIs
  table6_lopo.tex              leave-one-project-out, all tasks

Every table reports macro-F1 with AND without the Documentation class.
"""


def main():
    raise NotImplementedError


if __name__ == "__main__":
    main()
