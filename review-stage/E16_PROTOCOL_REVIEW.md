**Verdict: revise before running the pilot.** The 200-generation budget is modest, but the matcher and gate currently allow misleading results. The full run needs an explicit free-text voting rule.

I checked the CSVs and annotation JSONs. No experimental models ran; no files changed. A fresh same-family reviewer independently checked the design; this is a provisional internal review.

1. **Filter malformed and questionable items before sampling.**  
   All 16 countries have 500 questions. The `count >= 2` filter retains **6,644**, dropping **1,356**; country drops range from 39 in South Korea to 158 in Northern Nigeria. However:
   - China `New-en-04` has a blank local-language question despite qualifying gold.
   - Ethiopia `New-pe-66` contains `""` in a qualifying answer list. Substring matching against it accepts every generation.
   - Qualifying answers can coexist with stronger “not applicable” responses: West Java `Al-en-32` gives “tumpeng” two votes for Thanksgiving, versus three “not applicable.”

   **Minimal fix:** reject blank questions, remove gold aliases that normalize to empty, and review items where “not applicable” ties or exceeds the largest substantive answer count.

2. **The proposed matching rule is not sound across these answer styles.**  
   A concrete false positive: China `Al-en-16` has gold `"3"`; unrestricted substring matching accepts `"13"`. Containment also accepts negated answers and lists containing a correct answer alongside incorrect alternatives. Korean and Amharic should not receive unrestricted substring matching simply because of their scripts.

   NFKC also leaves relevant distinctions unresolved: Iran `An-ar-08` lists Persian digits `۷`, `۶`, `۵`; ASCII `7`, `6`, `5` will fail.

   **Minimal fix:** require whole-answer equality for numeric answers, normalize decimal digits, and use explicit language-aware alias rules. Prefer conservative normalized phrase equality as the baseline; audit any containment extension before using it.

3. **`count >= 2` is defensible as an agreement filter, not exhaustive correctness.**  
   It means repeated support, not majority consensus. **5,318 retained questions also contain count-one answer groups**, which the protocol would reject even when an annotator supplied that answer. Annotation-count sums vary and should not be assumed to represent distinct annotators.

   **Minimal fix:** call the outcome “agreement-supported answer matching.” In the human audit, distinguish valid count-one answers, missing aliases, and genuinely wrong answers. Report selection losses by country.

4. **The local-language columns are broadly appropriate.**  
   `Question` contains local-language questions; `answers` generally contains local forms, while `en_answers` supplies English equivalents. But local lists legitimately include Latin forms such as `KFC`, `WPS`, and “United States of America.”

   **Minimal fix:** explicitly request an answer in the question’s language. Treat script mismatch as a diagnostic requiring interpretation; it cannot identify language reliably, especially among the Latin-script languages.

5. **The budget is reasonable; the gate needs repair.**  
   The pilot caps output at **4,800 generated tokens**, plus prompt processing. These are 200 generation requests, each potentially requiring multiple decoding forward passes. Add a wall-time cap and record actual speed.

   The audit rule has two problems:
   - Above 80% matching, fewer than 40 mismatches exist, although the gate permits rates up to 90%.
   - Pooling errors from 40 mismatches and 20 matches does not estimate overall matcher error without prevalence weighting.

   **Minimal fix:** audit all 200 if feasible, with competent language coverage. Otherwise specify stratified sampling, use all available cases when a stratum is small, and report false-positive and false-negative rates separately. Check failures by country; a pooled 10–90% match rate can hide entire countries at floor.

6. **Resolve free-text plurality before authorizing the full run.**  
   Correctness matching does not establish whether two generated answers express the same vote. Exact-string voting splits synonyms; treating all correct answers as one vote uses gold information and can merge genuinely different acceptable answers.

   **Minimal fix:** freeze answer-equivalence classes and tie handling independently of correctness. Split calibration/test by shared question ID across countries, and bootstrap those template IDs. The six broad topics are not substitutes for template clusters.

BLEnD contamination remains unknown. Keep that limitation explicit and describe results as answer-production stability on this benchmark. A single-model greedy pilot can validate mechanics and scoring, but cannot establish that the later five-model design will yield enough reliable singletons.