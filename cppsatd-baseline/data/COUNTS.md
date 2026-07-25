# Published Counts — Expected vs Actual

**Owner:** Rowshan · **Due:** W0 · **Status:** TEMPLATE — not yet verified
**G0 blocker.** The paper cites these numbers and a reviewer with the CSV open will check
them. Every mismatch is documented here, never silently accepted. Where expected and
actual disagree, **the paper uses the actual (verified) figure** and says so.

| Claim | Expected | Actual | Match? | Note |
|---|---|---|---|---|
| total comments (`cppsatd.csv`) | 531,367 | | | |
| manually annotated | 35,098 | | | |
| candidate SATD (ETF + HTF) | 18,973 (= 13,739 + 5,234) | | | |
| sampled non-candidates | 16,125 | | | |
| confirmed SATD | 13,044 | | | |
| Design/Code | 8,225 | | | |
| Requirement | 3,913 | | | |
| Defect | 438 | | | |
| Test | 422 | | | |
| Documentation | 46 | | | |

Sanity identities to check explicitly (they are how transcription errors surface):
- 18,973 + 16,125 = 35,098
- 8,225 + 3,913 + 438 + 422 + 46 = 13,044
- class skew Design/Code : Documentation = 8,225 : 46 ≈ **179:1** (this is the RQ4 number)

## The 13,044 vs 13,069 discrepancy

25 additional SATD comments were found inside the sampled NON-candidate set. Resolve this
explicitly here, then state in the paper **which figure each table uses and why**:

- **13,044** = confirmed SATD within the 18,973 candidates. Used for T2 (five-class).
- **13,069** = 13,044 + the 25 found among non-candidates. Relevant to T1 (full-set
  detection), where those 25 are the keyword baseline's only false negatives.

*(Fill in what the CSV actually shows. If the 25 are not separately identifiable in the
data, say so — that is itself a finding for the paper and a limit on T1.)*

## Per-project breakdown

| Project | Comments | Annotated | Candidates | Confirmed SATD |
|---|---|---|---|---|
| TensorFlow | | | | |
| ReactNative | | | | |
| Godot | | | | |
| Bitcoin | | | | |
| Swift | | | | |

Needed for the leave-one-project-out protocol; a project contributing almost no
Documentation examples is worth knowing before the LOPO runs, not after.
