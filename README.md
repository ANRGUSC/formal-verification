# CC2Lean development records for arXiv v1

This snapshot covers the 50 functions used to tune the verification tools. The results describe those revisions on these functions and cannot estimate performance on new code. This is a development subset of a broader benchmark.

The [manifest](cc2lean/cohort/dev.json) identifies each function and its source. The [four scorecards](cc2lean/results) contain the reported profile labels, including reference-based classifications. The development selection did not change in the portability parsing pass.

## Protocol and interpretation

One AI agent wrote each contract from the source and documentation without seeing prover output. A second agent reviewed it. The protocol specified a satisfiable precondition, native comparisons on 200 inputs and checks on 200 altered outcomes. No independent human review is documented in these records.

The protocol identified D12, D13, D14, D15 and D35 as conflicting with the reference implementation on particular admitted inputs. Those inputs were intentionally omitted from ordinary sampling. The five conflicts limit standard proof coverage to 45 of 50 under these specifications. The aggregate scorecards classify eight inconclusive tool outcomes using reference runs, six on Cortex-M (D12, D14 and D15 on each profile) and two on RV32IMC (D13 and D14).

## Provenance

These are development records from ANRGUSC's formal-verification benchmark. The manifest is unchanged. Only the top-level external evidence URL was omitted from each profile JSON. No results, timings or classifications were altered. ORIGINAL-SHA256.txt identifies the original files by content. SHA256SUMS covers the files in this snapshot.

The protocol committed to the original development kit via the SHA-256 digest of its checksum manifest, fa6d194d46856d8da51bd5f71e30954042d11daa1ef6371527a2f725262d53ea. A digest cannot reconstruct the missing contract bodies or samples. These records support an audit of reported outcomes, not a replay of the development campaign.
