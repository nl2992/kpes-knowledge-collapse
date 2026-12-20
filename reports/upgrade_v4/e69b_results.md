# E69b results (run 2026-12-20; protocol e69b_protocol.md frozen before the test seeds were inspected)

Fitted on 600 development scenarios (split seeds 0 to 4 and 10 to 14), tested once on 300 fresh scenarios (seeds 20 to 24). Code experiments/e69b_recalibrated_rule.py, output experiments/e69b_recalibrated_rule.json.

Fitted thresholds. A single tau is 0.50, the same as the hand-set rule, and utility is flat between 0.45 and 0.70. Size-specific thresholds are 0.45 for k=3 and k=5 on HELM and LRB small and 0.15 for the single-size benchmarks.

Test accuracy. v3 (single tau) .7916, v3b (size-specific) .7947, calibration-accuracy selection .7972, always expand .7927, status quo .7764, oracle .7988.

| contrast on the test scenarios | v3 | v3b |
|---|---|---|
| minus calibration-accuracy selection, pp | -0.57 [-1.00, -0.24] | -0.25 [-0.35, -0.16] |
| minus best fixed policy (always expand), pp | -0.11 [-0.59, +0.28] | +0.20 [+0.03, +0.40] |
| minus status quo, pp | +1.51 [+1.07, +2.02] | +1.83 [+1.19, +2.55] |
| regret reduction versus calibration-accuracy selection | -3.7 | -1.6 |

Criteria. E69-a (regret at least 20 percent below calibration-accuracy selection) not met. E69-b (at least +1 pp over the best fixed policy) not met for both rules (v3b +0.20). E69-c (within 0.5 pp of calibration-accuracy selection at a quarter of its calibration cost) met for v3b (lower bound -0.35) and not for v3 (lower bound -1.00).

Reading. Recalibrating the threshold leaves the main finding unchanged (the single threshold stays at 0.5). Allowing it to depend on ensemble size brings the rule to within 0.25 pp of calibration-accuracy selection with one calibration evaluation instead of four, and gives a small gain over always expanding (+0.20 pp). It does not beat calibration-accuracy selection. The scenarios reuse the cached benchmarks, so this is a check of scenario draws and not of new data.

Correction (ARIS round 4). After the tie-break fix (calibration-only rankings) the fitted single tau is still 0.50, the stratified thresholds are 0.45 (k=3 and 5 on HELM and LRB small) and 0.10 (single-size benchmarks), and v3b is -0.24 pp [-0.34, -0.14] versus calibration-accuracy selection, +0.20 [+0.03, +0.40] versus always expand, +1.87 [+1.22, +2.62] versus the status quo; v3 is -0.59 [-1.02, -0.26]. The thresholds are stratified by benchmark and size, so the gain is not an isolated size effect. Cost is a candidate-policy-evaluation proxy and the bootstrap ignores question overlap across seeds, so the deficit is descriptive.
