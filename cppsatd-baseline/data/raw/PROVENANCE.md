# Data Provenance

**Owner:** Rowshan · **Status:** ✅ complete · **Verified:** Sun 26 Jul 2026

Canonical identifier: **`10.5281/zenodo.15562944`** (May 2025) — confirmed the latest of
three versions of concept `15275192` via the Zenodo API on 25 Jul 2026:
15275193 (24 Apr) → 15284981 (26 Apr) → **15562944 (31 May)**.

| Field | Value |
|---|---|
| Zenodo DOI (cite this) | `10.5281/zenodo.15562944` |
| Record version string | **(none)** — the record sets no `metadata.version`. Recorded as "(none)", not left blank |
| Download date | 26 Jul 2026 |
| Downloaded by | Rowshan Mannan |
| License | **CC BY 4.0** — confirmed on the record itself (`metadata.license.id = cc-by-4.0`) |
| Creators | Pham, Phuoc · Sridharan, Murali · Esposito, Matteo · Lenarduzzi, Valentina |
| Descriptor paper | arXiv:2505.01136 |

---

## 1. ⚠️ Acquisition decision — resolved, and it is not the obvious one

**The canonical May record ships exactly one file: `Replication_package.zip`, 5,110,610,895
bytes.** It exposes no standalone files. The April record `15284981` ships the same
material unzipped, as five standalone files.

**Decision: pull the standalone files from the April record `15284981`, cite the May DOI
`15562944`.** Rationale:

- 5.06 GB of the 5.1 GB bundle is `repos.zip`, raw C++ source. **No task in this project
  reads it** — `preceding_code` and `succeeding_code` ship inside `cppsatd.csv`. Pulling
  the bundle would cost 5.1 GB to obtain 319 MB of usable data.
- The two records are byte-identical where they overlap. `repos.zip`,
  `Annotation_Reference_Document.pdf`, and `manual_annotations.csv` carry **identical
  MD5s across records 15275193 and 15284981**, which is Zenodo's own evidence that the
  later versions re-published the earlier files unchanged rather than revising them.
- Every file below was checksum-verified against the Zenodo manifest **after** download
  (§2). Nothing is trusted on the basis of file size alone.

**What this pins and what it does not.** The bytes we compute on are verified against the
April record's manifest. The claim "these bytes are what is inside `Replication_package.zip`"
rests on the cross-record MD5 identity above, not on having unzipped the 5.1 GB bundle.
That is a documented, bounded gap. If a reviewer or the artifact evaluation demands
bundle-level verification, download `Replication_package.zip` once and compare — it
changes nothing else in the repo.

**`repos.zip` (5.06 GB) is deliberately not on disk.** If RQ5 or a reviewer ever needs it,
it is one `curl` away and its MD5 is recorded below.

---

## 2. File checksums

Verified 26 Jul 2026. Reproduce with:

```powershell
Get-ChildItem data\raw -File | ForEach-Object {
  "{0}`t{1}`t{2}" -f $_.Name, $_.Length, (Get-FileHash -Algorithm MD5 $_.FullName).Hash.ToLower()
}
```

| File | Bytes | MD5 (Zenodo manifest) | On disk | Verified |
|---|---|---|---|---|
| `manual_annotations.csv` | 21,703,040 | `89c3f1717951a476e6a2b545aee2ff1f` | ✅ | ✅ exact |
| `cppsatd.csv` | 297,397,565 | `e5a22a899d019bafd5a1316cac02c27a` | ✅ | ✅ exact |
| `Annotation_Reference_Document.pdf` | 195,094 | `edadfd21c41c897bb0ca57858688bf15` | ✅ | ✅ exact |
| `cppsatd.data.extraction.zip` | 11,165 | `b9bb2d1978e1d8b1ef969c83f56f5c23` | ✅ | ✅ exact |
| `repos.zip` | 5,056,782,095 | `0591a18975ba6c6b42a53942fc272445` | ⬜ not downloaded | — (see §1) |
| `Replication_package.zip` (May bundle) | 5,110,610,895 | `a5ad54c5be4315bd22543846254adbce` | ⬜ not downloaded | — (see §1) |

`data/raw/` is gitignored. These checksums are the committed record of what it held.

---

## 3. Replication package contents

Extracted from `cppsatd.data.extraction.zip` into `data/raw/cppsatd.data.extraction/`.
The ETF/HTF patterns **ship with the package** — no email to the authors was needed, and
they must **not** be re-derived from PENTACET, which would produce a different Table 1.

| Artifact | Path in package | Count | Verified |
|---|---|---|---|
| ETF patterns | `cppsatd.data.extraction/easy_to_find_features.txt` | **21** | ✅ exact |
| HTF patterns | `cppsatd.data.extraction/hard_to_find_features.txt` | **656** | ✅ exact |
| ETF matcher | `cppsatd.data.extraction/etf_extraction_pipeline.ipynb` | cells 1, 35 | ported to `src/candidates.py` |
| HTF matcher | `cppsatd.data.extraction/htf_extraction_pipeline.ipynb` | cells 5, 8, 9 | ported to `src/candidates.py` |
| README | `cppsatd.data.extraction/README.md` | — | ✅ |

Neither pattern file ends with a newline; both are comma-terminated per line except the
last. That detail is load-bearing — see `src/candidates.py` and COUNTS.md §3.

---

## 4. Derived files, and how to regenerate them

| File | Produced by | Purpose |
|---|---|---|
| `data/candidates.csv` | `scripts/derive_candidates.py` | the T1b membership list; the CSV ships no candidate flag |
| `data/CEILING_STATS.json` | `scripts/derive_candidates.py` | Table 1 |
| `data/DEDUP_STATS.json` | `scripts/dedup_report.py` | DEDUP_REPORT.md |
| `data/SCHEMA_STATS.json` | `scripts/profile_schema.py` | SCHEMA.md §1–§7 |
| `data/TOKEN_STATS.json` | `scripts/profile_tokens.py` | SCHEMA.md §8 |
| `data/splits/*.json` | `python -m src.splits` | frozen splits; `MANIFEST.json` pins the input SHA-256 |

The split manifest records `input_sha256` of `manual_annotations.csv`, so "the splits were
built from this exact file" is a checkable claim rather than a promise
(`tests/test_splits.py::test_manifest_pins_the_input_csv`).
