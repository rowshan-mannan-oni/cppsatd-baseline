# CppSATD Schema

**Owner:** Rowshan · **Due:** W0 · **Status:** TEMPLATE — not yet filled
Hamim and Mainul both build against this file. Get it right before they start.

## Fields

| # | Field | Type | Null rate | Notes |
|---|---|---|---|---|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |
| 5 | | | | |
| 6 | | | | |
| 7 | | | | |

*(Seven fields per the descriptor. Fill in the real names as the CSV reports them —
including the exact spelling of `commenttext`, `preceding_code`, `succeeding_code`, since
every module string-references them.)*

## Label encoding

| Column | Values as they literally appear in the CSV | Maps to |
|---|---|---|
| binary label | | SATD / non-SATD |
| type label | | Design/Code, Requirement, Defect, Test, Documentation |

Record the literal strings, including case and any whitespace. Silent label-string drift
between modules is a real and annoying bug class.

## Context length distributions — **Mainul needs these in W3**

This determines how much of condition C4 (full preceding + full succeeding) actually
survives CodeBERT's 512-token limit. If most C4 inputs truncate, C4 is really "C-whatever
fits" and the paper must say so.

### `preceding_code`

| Stat | Lines | Tokens (CodeBERT tokenizer) |
|---|---|---|
| mean | | |
| median | | |
| p75 | | |
| p90 | | |
| p95 | | |
| p99 | | |
| max | | |
| % empty | | |

### `succeeding_code`

| Stat | Lines | Tokens (CodeBERT tokenizer) |
|---|---|---|
| mean | | |
| median | | |
| p75 | | |
| p90 | | |
| p95 | | |
| p99 | | |
| max | | |
| % empty | | |

### Truncation rate per context condition

comment + context, measured with the CodeBERT tokenizer at max_length 512:

| Condition | % inputs truncated | Mean tokens |
|---|---|---|
| C0 comment only | | |
| C1 ±1 line | | |
| C2 ±4 lines | | |
| C3 ±16 lines | | |
| C4 full | | |
| C2p 4 preceding only | | |
| C2s 4 succeeding only | | |

**Asymmetry check for contribution C3:** if `preceding_code` and `succeeding_code` have
materially different empty-rates or length distributions, then any C2p-vs-C2s difference
is partly an input-length artifact rather than a directional-information effect. Measure it
here so the RQ3 result can be interpreted honestly rather than defended after review.
