# Novelty matrix (verified 2026-12-04 by web search; abstracts and listings only, full texts not read)

Scope: the coverage-versus-voting result is established on HELM MMLU only; other pools are null or mixed. KPES claim in one line: ensemble error splits into unavailable knowledge (coverage) and present-but-outvoted knowledge (suppression); coverage-based selection raises availability but voting does not retain it; reliable minority knowledge is lost under plurality; cultural distortion is only tested narrowly (null on the US/UK tie-break).

| Paper | What it does | Overlap with KPES | What KPES adds / does differently | Verified |
|---|---|---|---|---|
| Kim et al., Correlated Errors in LLMs (ICML 2025) | Measures error correlation across many models | Motivates correlated failure | Decomposition into coverage vs retention; selection and aggregation consequences | known venue; not re-searched |
| Turkmen et al., Don't Always Pick the Highest-Performing Model (arXiv 2602.08003; ICML and NeurIPS 2026 listings) | MI-based greedy ensemble selection under query budget, Gaussian-copula error floor | Closest on selection under correlated errors | KPES tests a coverage selector and shows voting loses the added coverage; reports the MI-style selector as a baseline | yes (abstract); final venue unconfirmed |
| Zhang et al., Mixture of Complementary Agents (arXiv 2605.24048) | Greedy complementarity-based proposer selection for a summariser | Selection for complementarity | KPES separates availability from retention and measures suppression share | yes (abstract); a NeurIPS 2025 listing with the same title exists, date mismatch unresolved |
| Kim, Are Diversity Metrics Measuring Diversity? (arXiv 2607.20768) | Capability-controlled audit; strict joint-correctness diversity nearly collinear with 1 - accuracy | Capability confound for diversity metrics | KPES controls capability with matched pools and reports suppression, not metric validity | yes (abstract) |
| Kim, Where Do LLM Ensemble Gains Come From? (arXiv 2610.18786) | Matched-control decomposition of candidate gains for generating aggregators | Gain decomposition | KPES decomposes error for answer-selecting aggregators into coverage, retention and parsing loss | yes (abstract) |
| Cai et al., ARBITER (arXiv 2605.26172) | Same-model sampling basins; majority vote failures with the right answer present | Wrong-majority with correct answer available | Cross-model ensembles; selection side; cultural benchmarks | yes (abstract) |
| Liu et al., The Consensus Trap (arXiv 2604.17139) | Majority voting collapses with a corrupted majority; token-level collaboration | Majority outvotes correct minority | Natural (non-adversarial) suppression, measured | yes (abstract); bib title matches the current arXiv title |
| Wright et al., What and Whose Knowledge? (EMNLP 2026 main, pp. 35186-35203, arXiv 2510.04226) | Epistemic diversity of single LLMs | Knowledge diversity framing | Ensemble-level, per-item accounting | yes (ACL Anthology listing) |

Gaps found: none of the checked abstracts reports the coverage / retention / parsing-loss accounting with exact attribution, nor a reliable-singleton analysis under option rotation. This is a statement about abstracts only; a full-text read of Turkmen et al. and Zhang et al. is still required before claiming novelty in print.

## Additions (2026-12-04, second pass)
- Audit item A02 names a "Ram 2026" paper. A web search for an LLM-ensemble paper by that name found nothing; unresolved, ask the auditor for the exact citation before the paper claims novelty over it.
- Wisdom of LLM Crowds: Aggregation and Contamination in Language Model Ensembles (arXiv 2607.18269). Search-summary read of the abstract; a second reviewer confirmed the weighting claim in section 3.4 of the full text (not read by us). Overlaps our aggregation findings; not yet cited or read in full. Must be read before submission.
- Hidden Clones (arXiv 2603.17111, vision-language models): same-family correlated errors reduce effective voters. Related, different modality; optional citation.
