# Annotating the free-form answers (E65)

Written 2026-12-16, before any human judgment. The automatic E54 results were already known, so this is a post hoc study.

## For the organiser
1. Build the sheets: `python experiments/e65_annotation.py build`. They appear in `data/raw/blend/e54_annotation/sheets/`, one CSV per country (16). This folder is not tracked by git.
2. Recruit **two annotators per country** who read the language and know everyday life there. North Korea and South Korea have separate sheets, as do Indonesia and West Java; use annotators who know that particular place.
3. Give each annotator only their sheets and the section below. Keep `key.json` back: it says which model wrote which answer.
4. Before sending anything out, check the dataset's licence, your institution's rules on recruiting and paying annotators, and whether ethics review is needed. None of these has been checked yet.
5. Collect the filled sheets as `DIR/<annotator_1>/*.csv` and `DIR/<annotator_2>/*.csv`, keeping file names. Each of the two folders holds one annotation per country; the same person does not have to fill a folder for every country.
6. Score: `python experiments/e65_annotation.py score DIR`. If the two disagree, the script writes `disagreements.csv`; a third person fills its `judgment` column and saves it as `adjudicated.csv`. Then score again.

## For annotators
Each row is one answer to one question. Several rows can share a question. Work alone; do not discuss rows with the other annotator.

**judgment** (required): `yes`, `no` or `unsure`.
- `yes`: a person from this country would accept it as a correct answer to this question.
- The reference answers are a guide, not the full list. A correct answer that is not listed is still `yes`.
- Accept spelling variants, synonyms and transliterations.
- A longer sentence that contains a correct answer is `yes` if it commits to that answer. If it lists several options hoping one is right, or contradicts itself, it is `no`.
- Judge the answer, not the grammar. An answer in the wrong language is `yes` if it is clearly right.
- `unsure`: you cannot tell. Say why in **comment**.

**group** (optional): within one question, give the same number to answers that mean the same thing (for example `1`, `1`, `2`). Leave it blank if the answer matches no other. Group by meaning, not by whether the answer is right.

Do not use a chatbot, a language model or machine translation to decide. Web search is fine for checking a fact.

## Scoring rules, fixed now
- Primary: `unsure` counts as wrong. Sensitivity: `unsure` counts as correct.
- Two answers are one vote only if both annotators grouped them.
- Plurality ties and intervals follow E54.
- Agreement is reported as percent and Cohen's kappa, overall and by country, whatever the value.
- The E54 numbers stay as reported; these are added beside them.
