# E16 protocol (draft v1, 2026-12-04): short-answer retention check in local languages
Status: pilot only. The full run is not authorised until the pilot report is reviewed.

## Data (frozen counts)
BLEnD short-answer questions, `external/BLEnD/data/questions/<Country>_questions.csv` (500 per country, 16 countries = 8,000) with annotation groups in `data/annotations/<Country>_data.json`. Question text is the local-language `Question` column (for US and UK this is English). Gold = annotator answer groups with `count >= 2` (agreement-supported answers; this is repeated support, not majority consensus, and it rejects count-one answers that annotators did supply, which the audit measures). Before sampling: drop questions with a blank local-language question, remove gold aliases that normalise to empty, and drop items where a "not applicable"-type answer ties or exceeds the largest substantive answer count. Retained: 6,644 of 8,000 under `count >= 2` before the other filters; drops per country (39 in South Korea to 158 in Northern Nigeria, plus the new filters) are reported.

## Matching rule (frozen before any generation)
Conservative normalised phrase equality: NFKC, casefold, strip surrounding punctuation and whitespace, collapse whitespace, map all Unicode decimal digits (e.g. Persian, Arabic-Indic) to ASCII. The generation is the first line of output, cut at the first sentence-final punctuation. Correct iff the normalised generation equals a normalised alias in an agreement-supported group's local-language `answers`. Numeric gold requires whole-answer equality, so "13" never matches "3". No containment, no negation handling, no LLM judge, no translation in the pilot; a containment rule may be added later only after the audit shows equality misses valid answers. The prompt asks for a short answer in the question's language. Diagnostics reported (not rules): empty, truncated at the token cap, script different from the question's (interpretation only, unreliable among Latin-script languages).

## Pilot (the only run authorised now)
- 200 questions: 12 or 13 per country after dropping questions without consensus answers, seed 20261207, at most 3 per topic per country.
- One model, Qwen3-1.7B (smallest cached, fastest), thinking disabled, greedy decoding, `max_new_tokens = 24`, one generation per question, local GPU only, 200 generation requests (at most 4,800 generated tokens). Wall-time cap 15 minutes; actual speed recorded. Prompt: the question text only, with a fixed system line "Answer with a short phrase."
- Outputs: raw generations, normalised forms, match decisions in `data/raw/blend/e16_pilot/`, plus `reports/e16_pilot.md`.
- Gate for the full design: pooled match rate between 10% and 80%, no country at floor (0 matches) unless explained, under 10% empty or truncated, and a manual audit by the authors (human step). Audit all 200 decisions if feasible, with competent language coverage; otherwise a stratified sample (by country, using all cases in small strata) with false-positive and false-negative rates reported separately, distinguishing valid count-one answers, missing aliases and genuinely wrong answers.

## Full run (not authorised; to be frozen after the pilot)
Five models, sampled generation (temperature 0.7, 6 samples per question: 3 prompt wordings x 2 seeds), reliable member = correct in at least 5 of 6, unreliable-wrong = at most 1 of 6, same singleton and plurality definitions as E14, frozen top-k and greedy ensembles recomputed on a calibration sample, template-cluster bootstrap by topic. Cap to be set from the pilot's measured speed.

## Open design points for the full run (must be frozen before it is authorised)
Free-text plurality needs answer-equivalence classes defined independently of correctness (e.g. exact normalised-string classes, with tie handling by calibration rank), since merging all correct answers would use gold information. Calibration and test are split by shared question ID across countries (templates), and the bootstrap clusters on those IDs; topics are not template clusters. Results describe answer-production stability on this benchmark; BLEnD contamination is unknown. A single-model greedy pilot validates mechanics and scoring only and cannot show that the five-model design will yield enough reliable singletons.

## Non-claims
A pilot measures feasibility only. Matching error is expected to be language-dependent, so cross-language comparisons of retention require the manual audit first.

## v2 amendments after the failed pilot (2026-12-05; Codex review pending, no run authorised)
Pilot v1 failed its gate (`reports/e16_pilot.md`: match 8.4%, 38% truncated, 7 of 16 countries at zero). Changes for a second pilot, same 200 questions and model so that only the prompt and decoding differ:
1. Prompt: a fixed system line plus three worked examples per language written in the question's language, each ending in a bare one-to-three-word answer; examples come from BLEnD questions outside the 200-item sample and are listed in the protocol file before running.
2. Decoding: `max_new_tokens = 48`, stop at the first newline, greedy.
3. Matching: primary stays strict normalised equality. A secondary containment match is reported alongside (token-boundary for space-delimited scripts, plain substring for Chinese, Korean and Ge'ez; numeric gold requires whole-answer equality), clearly labelled secondary and used only to size the equality rule's miss rate in the manual audit.
4. Gate unchanged, plus: truncation under 10% and no country at zero matches without a stated reason.
5. If pilot v2 also fails, E16 is dropped from the paper plan and recorded as a limitation, not retried with a larger model without a new budget decision.

### v2.1 (after Codex batch review, 2026-12-05)
- Budget: worst-case output 200 x 48 = 9,600 tokens plus few-shot inputs; the 15-minute wall cap stays, timed from the first generation; if fewer than 200 questions finish, the gate is judged on those that did and the missing countries are listed, never imputed.
- Examples: three per language, chosen before running as the first three questions (by ID) of each country's file that are not in the 200-item sample and share no question/template ID with any sampled question in any country (translated counterparts could leak answers); the example list is written into this file and `data/raw/blend/e16_pilot_v2/examples.json` before the run.
- Containment: diagnostic only and human-adjudicated; it is not a false-negative estimate for equality (negation, lists and incidental substrings can match). Boundary and numeric handling are fixed as above, and false positives are audited separately. Korean and Ge'ez use token-level matching unless the audit shows otherwise.
- Implementation: v2 lives in a separate runner and output path (`data/raw/blend/e16_pilot_v2/`); v1 outputs stay as they are; thinking stays disabled; the newline stop is implemented at generation time.
- A successful pilot v2 shows mechanics and scoring feasibility only, not enough singletons for the five-model study; the human audit remains an unmet gate.
