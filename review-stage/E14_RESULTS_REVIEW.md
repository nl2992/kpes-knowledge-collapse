**Verdict: the H1/H2/H3 decisions are correct, but the interpretation and interval labels need revision.** Review completed read-only; no files changed.

The frozen rules give:

| Hypothesis | Evidence | Correct verdict |
|---|---|---|
| H1 | 26 singletons ≥ 20; lower bound .513158 > .50 | Supported, narrowly |
| H2 | Acquired-minus-retained upper bound −.524536 < 0 | Supported as a descriptive contrast |
| H3 | Lower bound −.010286 does not exceed 0 | Not supported |

H3’s frozen support rule is **lower bound > 0**; the observed negative lower bound establishes failure to meet that rule.

Ranked minimal fixes:

1. **Remove “probably/most likely position-linked.”** The earlier 24.4% versus 18.4% compares winners with a **uniform-distractor benchmark**; E15 compares winners with **members’ wrong answers**. The sample and prompt mix also change. A nonsignificant result for this different contrast does not isolate position as the explanation. Replace the inference in [main.tex:230](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/paper/main.tex:230) and [e14_results.md:18](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/reports/e14_results.md:18) with:
   
   > “The rotation-controlled follow-up did not support the prespecified US/UK tie-break contrast; it does not establish the explanation for the earlier excess against a uniform-distractor benchmark.”

   Likewise, change “finds no US/UK preference” to “finds no evidence of a US/UK preference.”

2. **Correct the blanket 97.5% interval description.** The code uses 97.5% for primary H1, the H2 difference, and H3’s D, but **95%** for decomposition terms, secondary thresholds, rotation analyses, incidental coverage, and the individual H2/H3 shares. See [e14_analysis.py:68](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/experiments/e14_analysis.py:68). Both the report introduction and appendix currently imply all displayed intervals are 97.5%. Minimal replacement:
   
   > “Primary decision intervals are 97.5%; other reported intervals are 95%.”

   This does not change the primary verdicts.

3. **Complete the scoring disclosure and remove unsupported numerical reassurance.** D1 is substantively disclosed: the appendix acknowledges unnatural continuation tokenisation and untested accuracy effects; metadata confirms 30,720/30,720 mismatches per model. However, explicitly state that the frozen **abort requirement was waived**, with checks recorded instead. Add the full-logits versus `logits_to_keep=1` execution difference to the deviation record and briefly to the appendix. The report’s assertion that this can change logits “in the last digits only” is not demonstrated by the supplied evidence; remove it or support it with a comparison. Qwen2.5-1.5B is absent from both frozen ensembles, which limits this execution difference’s relevance to H1–H3.

4. **Fix the rotation statement.** [e14_results.md:8](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/reports/e14_results.md:8) incorrectly says every top-k rotation interval includes values below .50. Rotation 3 is approximately **[.506, .794]**. Replace “every” with “three of four.” These rotation intervals are secondary 95% intervals.

5. **Keep H1’s interpretation conditional and label appendix sensitivities secondary.** “Supported, narrowly” is appropriate: the lower bound clears the threshold by 1.316 percentage points. Greedy at 11/5 has lower bound .434524, so it does not support a majority-error claim under that sensitivity; it does not overturn the frozen top-k primary result. Avoid implying suppression proper alone exceeds .50: its estimate is .548, but its interval is [.442, .644]. The appendix already reports that distinction adequately.

**Number check:** I found no mismatched E14/E15 numerical values in the paper’s BLEnD paragraph or follow-up appendix relative to the JSON, allowing for rounding. The definite numerical reporting error is the report’s rotation statement; the interval-level descriptions are also inaccurate.