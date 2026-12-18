# Responsible NLP checklist: draft answers (2026-12-17)

Draft from the paper text. Items marked ASK need an answer from the authors; nothing here has been entered into any submission form.

| Item | Draft answer | Status |
|---|---|---|
| A1 Limitations section | Yes: "Limitations" after the Discussion. | ready |
| A2 Potential risks | Yes: "Ethical considerations" (profiling or excluding communities; coarse regional labels; US/UK contrast). | ready |
| B1 Cite creators of artifacts | Yes: HELM, MMLU, LLMRouterBench, CulturalBench, BLEnD, MMLU-Redux, INCLUDE; models named in the appendices. | check each model card is cited or named |
| B2 Licences of artifacts | Partly stated (INCLUDE Apache-2.0 in the appendix). | ASK: licence terms for each benchmark and each model, and for redistributing model outputs |
| B3 Use consistent with intended use | Benchmarks are used for evaluation only. | ASK: confirm for LLMRouterBench cached responses and CulturalBench terms |
| B4 PII / offensive content | No personal data collected (Ethical considerations). | ASK: whether BLEnD or CulturalBench items were screened for offensive content |
| B5 Documentation of artifacts | Languages, countries and sizes are given in the Setup and appendices. | ready |
| B6 Statistics of data | Yes: item counts, splits, groups in Setup and appendices. | ready |
| C1 Model parameters and budget | Local inference on one 8 GB GPU plus CPU analysis; 4-bit quantised 7-8B models; GPU-hours not reported. | ASK: approximate GPU-hours, and the API cost of the Codex CLI CulturalBench runs |
| C2 Hyperparameters | Fixed in advance and stated in the Setup and appendices. | ready |
| C3 Descriptive statistics | Intervals, seeds and bootstrap units stated. | ready |
| C4 Existing packages | Libraries and versions in the README. | ready |
| D1 Annotator instructions | Yes: `reports/upgrade_v3/annotation_guidelines.md`. | ready |
| D2 Annotator recruitment and payment | Two annotators, one an author. | ASK: who the second annotator was, whether they were paid, and consent wording |
| D3 Consent for data use | No personal data collected. | ASK |
| D4 Ethics board | Not sought. | ASK: whether an exemption statement is needed |
| D5 Annotator demographics | Not collected. | ASK |
| E1 Use of AI assistants | Code, analysis scripts and drafting were done with an AI coding assistant, and the language was polished with AI tools. | ASK: confirm and state how the authors want this worded; the ACL form requires an answer |
