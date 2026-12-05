# E16 protocol (draft v1, 2026-12-04): short-answer retention check in local languages
Status: pilot only. The full run is not authorised until the pilot report is reviewed.

## Data (frozen counts)
BLEnD short-answer questions, `external/BLEnD/data/questions/<Country>_questions.csv` (500 per country, 16 countries = 8,000) with annotation groups in `data/annotations/<Country>_data.json`. Question text is the local-language `Question` column (for US and UK this is English). Gold = annotator answer groups with `count >= 2` (consensus answers); questions with no such group are dropped before sampling and the number dropped per country is recorded.

## Matching rule (frozen before any generation)
Normalise generation and gold strings by NFKC, casefold, strip surrounding punctuation and whitespace, collapse internal whitespace. A generation is correct if, after taking its first line, it equals or contains (token-boundary match for space-delimited scripts; plain substring for Chinese, Korean and Amharic/Ge'ez-script text) any normalised string in any consensus group's local-language `answers` list. No LLM judge and no translation in the pilot. Reported next to the match rate: share of generations that are empty, truncated at the token cap, or in a script different from the question's.

## Pilot (the only run authorised now)
- 200 questions: 12 or 13 per country after dropping questions without consensus answers, seed 20261207, at most 3 per topic per country.
- One model, Qwen3-1.7B (smallest cached, fastest), thinking disabled, greedy decoding, `max_new_tokens = 24`, one generation per question, local GPU only, 200 forward generations total. Prompt: the question text only, with a fixed system line "Answer with a short phrase."
- Outputs: raw generations, normalised forms, match decisions in `data/raw/blend/e16_pilot/`, plus `reports/e16_pilot.md`.
- Gate for the full design: match rate between 10% and 90% (outside this the matching rule or the model is uninformative), under 10% empty or truncated, and a manual read of 40 mismatches and 20 matches by the authors (human step) finding under 20% wrong decisions.

## Full run (not authorised; to be frozen after the pilot)
Five models, sampled generation (temperature 0.7, 6 samples per question: 3 prompt wordings x 2 seeds), reliable member = correct in at least 5 of 6, unreliable-wrong = at most 1 of 6, same singleton and plurality definitions as E14, frozen top-k and greedy ensembles recomputed on a calibration sample, template-cluster bootstrap by topic. Cap to be set from the pilot's measured speed.

## Non-claims
A pilot measures feasibility only. Matching error is expected to be language-dependent, so cross-language comparisons of retention require the manual audit first.
