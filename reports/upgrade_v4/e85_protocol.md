# E85 protocol, question-aware identification with a direct-answer control (frozen 2026-12-20 before any judge output was scored)

Question. Does reading the question help identify the correct minority answer beyond using a stronger model? Data: the 6,546 E31 held-out challenger pairs (plurality answer a0 against the best other candidate a1, 8,900 INCLUDE development items, outer language folds). Judge: Llama-3.1-8B-Instruct (4-bit), the same model used as the E45 ordinary member.
Arms, all net gain over plurality in percent of the 8,900 items when the arm overrides a0 with a1:
1. Question-plus-candidates judge (QC): the judge sees the question, the four options and the two candidates, and chooses between them. New inference.
2. Candidates-only judge (C): the judge sees only the two candidate answer texts, without the question stem. New inference. A control for answer-text priors.
3. Direct-answer restricted (D): the cached E45 letter logits of the same judge answering the question alone, restricted to the two candidates. This is the cost-matched direct-answer control and measures the stronger model, not question-aware comparison.
4. Direct Llama accuracy over all items against plurality accuracy (the stronger single model).
5. References from E31 and E76: the thresholded stacker rule (+1.37) and the calibrated probability average.
Success (frozen). QC is at least 1 pp above the stacker rule and has a positive paired interval over D. Lenient. QC is at least 0.5 pp above the stacker rule but level with D, which attributes the gain to the stronger model. Intervals: item bootstrap and language-cluster bootstrap. Outcome reading. QC above D supports question-aware identification, QC level with D supports stronger-model assistance, QC below the stacker supports the identification bottleneck for this judge.
