**Verdict: revise before accepting the restructure.** The headline numbers match the evidence to rounding. RQ1 → RQ2 flows well; RQ3 promises broader cultural conclusions than the experiment supports. The fresh reviewer agreed with these findings; assessment is provisional and same-family. No files were changed.

Ranked minimal fixes:

1. **State RQ3 as a narrow null.** In [main.tex:34](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/paper/main.tex:34) and line 57, replace “wins no more often” / “gives no extra advantage” with:  
   “We detect no additional US/UK advantage in this suppression contrast (+1.0 points [−1.0, +2.9]).”  
   The interval does not establish absence. The contrast concerns wrong winners on suppressed presentations, not the cultural composition of retained knowledge.

2. **Correct the interpretation of 62%.** At [main.tex:56](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/paper/main.tex:56), “plurality loses it 62%” conflates error with suppression. Use:  
   “In the frozen top-\(k\) ensemble, plurality is wrong on 62% of presentations of 26 reliable-singleton items [51, 73; 97.5% CI].”  
   Actual suppression accounts for 54.8 percentage points; 7.4 points occur when the reliable member itself answers incorrectly.

3. **Separate BLEnD’s positive gain from its failed criterion.** At lines 32 and 55, +1.7 is **macro-country coverage**, not worst-country coverage. Replace “but not … BLEnD” with:  
   “BLEnD gains 1.7 points of macro-country coverage, below the preregistered 3-point threshold, with unchanged voted accuracy.”  
   Restoring unchanged accuracy preserves the important difference from MMLU.

4. **Move supporting diagnostics out of RQ3.** The joint-failure bracket remains present, but it does not support cultural distortion. Move it after the contribution list or under availability. CulturalBench capability matching establishes that suppression persists; it does not establish cultural direction.

5. **Restore comparator and cost qualifications.** At line 56:
   - Say “no detectable gain” in the frontier pool.
   - Say “no detectable worst-group improvement **over the best single model**”; aggregation does improve over plurality.
   - Replace “help only below” with the tested pattern: gains at 0.1×/0.5× cost, a deficit at 1×, and negligible gains once gpt-5 joins. Restore the worst-dataset caveat.

6. **Name headline configurations.** Specify **top-\(k\) plurality error**. CulturalBench’s 56–82% covers \(k=3,5,8\); its 82% top-eight result and 89% full-ten capability result use different configurations.

The numeric audit supports **9.2/15.1/17.4**, **63/58/39/82%**, the named **38–41%** recovery contrasts, **+4.0 points**, **12% versus 79%**, the E14 intervals, **89% versus 42–68%**, and the cost values.

All seven former contribution themes remain represented. The bracket is misplaced, cost loses qualifications, and BLEnD loses its unchanged-accuracy result. Audits were not a separate old contribution and remain in the body at line 191; a short RQ2 pointer would suffice. No new experiments are needed for these fixes.