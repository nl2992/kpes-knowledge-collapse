# ARIS batch review (read-only). Do not run models; no files changed.
(1) reports/e14_natural_protocol.md plus the E14_VARIANT edits in experiments/e14_score.py and experiments/e14_analysis.py: does the natural-tokenisation variant fix the contextual token check for all five tokenizers, does anything else change between variants (chat template, padding, batching, logits_to_keep), is it sound to keep E12-calibrated frozen ensembles, is the reporting rule free of post-hoc rescue, is the 38,400-pass cap consistent, any bug in env-var plumbing (output dirs, json names, hashes)?
(2) reports/e16_protocol.md v2 amendments: sound and budget-safe?
(3) Final check of the page-limit edits in paper/main.tex: any content moved to appendix that the main text still relies on, dangling references, or claims that lost their qualifier.
Return verdict and ranked minimal fixes per part.
