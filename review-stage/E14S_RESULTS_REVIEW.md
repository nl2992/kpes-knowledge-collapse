**Verdict: the hypothesis verdicts are correct, and the abstract describes H1 honestly.** It preserves the roughly 60% descriptive result while explicitly disclosing that rescoring removes support under the frozen threshold. No hypothesis-number mismatches found.

- **H1:** 34 singletons meet the feasibility gate, but .605 [.489, .727] is **not supported**, in the protocol’s descriptive-only partial band. Secondary greedy results cannot rescue it.
- **H2:** −.616 [−.818, −.384] remains supported as a descriptive contrast.
- **H3:** +.009 [−.009, +.026] remains unsupported.

Minimal fixes:

1. [Results report, line 16](reports/e14_natural_results.md:16): accuracy increases for **all five models**. Replace the accuracy sentence with: “Accuracy increases by 0.065–2.786 percentage points across all five models.”
2. [Results report, line 13](reports/e14_natural_results.md:13): delete “because more singletons exist.” The interval widens, but the supplied results do not establish that explanation.
3. Report **34 singletons from 25 templates** in the [results table](reports/e14_natural_results.md:7) and [rescoring paragraph](paper/main.tex:278), as required by the frozen protocol.
4. [Appendix, line 274](paper/main.tex:274): qualify “its effect on absolute accuracy is untested” as referring to **E12**; E14-S now measures accuracy changes on the 640-item sample.
5. Clarify that the report’s decomposition interval [.445, .659] is **95%**; the decision intervals are 97.5%.

The abstract, contribution 2, and limitations need no substantive H1 revision. Review only; no files changed or models run.