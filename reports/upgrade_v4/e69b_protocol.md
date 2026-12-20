# E69b protocol, recalibrated diagnosis rule (frozen 2026-12-20, before any seed 20 to 24 number was inspected)

Motivation. E69 missed its criteria with a fixed threshold of 0.50 on the pool-absence share. The threshold was set by hand. Here it is fitted on development data and tested once on new scenarios.

Rule v3. Expand the pool if the calibration pool-absence share is at least tau, otherwise apply subject-competence weighted voting. tau is chosen from the grid 0.10, 0.15, ..., 0.90 to maximise mean test accuracy over the 600 scenarios of split seeds 0 to 4 and 10 to 14 (the E69 development and validation runs, now both treated as development). A second variant v3b adds a size term, tau_k fitted separately for k=3 and k=5 and one value for the single-k benchmarks pooled.

Test. 300 fresh scenarios (split seeds 20 to 24, new initial-pool draws, same four benchmarks and ensemble sizes). Policies, metrics, bootstrap and criteria E69-a, E69-b and E69-c as in e69_protocol.md, with the best fixed policy and tau fixed from development. The test set is read once.

Disclosure. The cached benchmarks are the same ones used in development, so this checks scenario draws and not new data. If the criteria fail the result stands and the E69 conclusion (a cheap screen above the status quo, not above calibration-accuracy selection) is unchanged.
