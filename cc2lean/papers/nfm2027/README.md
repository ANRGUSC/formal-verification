# NFM 2027 abstract

*Draft of December 26, 2026. Not submitted. Written with AI assistance and not yet reviewed by an author.*

[abstract.tex](abstract.tex) is the abstract of a regular paper on RV2Lean for
[NASA Formal Methods 2027](https://conf.researchr.org/home/nfm-2027). It covers RV2Lean only, because the
shared CC2Lean held-out set has not been run. The author list is still to be confirmed.

**Dates, anywhere on Earth:** abstract January 4, 2027, and paper January 11, 2027. A regular paper has at most
16 pages plus references, in LNCS style.

## Where each number comes from

All paths are in [RV2Lean at `aca16e7`](https://github.com/ANRGUSC/rv2lean/tree/aca16e7df69195cbed4f26090906fcfdfcd0e0fb).

| Claim | Source |
|---|---|
| 300 functions, ten projects, five targets fixed beforehand | `benchmarks/corpus/R2-PROTOCOL.md` |
| 262 and 246 summarized, 197 without excluded paths, 38 without a summary | `benchmarks/corpus/wide-r2-candidate.csv` and `wide-r2-baseline.csv`, seed 10, counted again for this draft |
| 63 not measured, no unsafe state admitted | The same files. 6,723 unsafe states were decided and 73 were not |
| 37 of the 38 return on no sampled input | `benchmarks/corpus/R2-RESULTS.md`, read from the table after the result was known |
| Six firmware claims: 3 conditional, 2 path-restricted, 1 disproved in the model | `evaluation/nfm2027/manifest.json`, final record of source `60aa379` |
| What a proof covers and assumes | `README.md`, `benchmarks/corpus/WIDER.md` and `evaluation/nfm2027/statements.json` |

"Summary" in the abstract is what RV2Lean calls a closed summary. "Earlier method" is the adaptive certificate.

## Before submitting

- The final NFM record matches every number in the abstract. Its second replay on GitHub was still running on
  December 26, so check that it passed.
- The ten-project test ran once, so its numbers don't change.
- The paper should also report the earlier test on five projects, which missed its pass mark (48.8% against 50%).
