# E40 feature expansion (development; CPU; experiments/e40_features.py -> e40_features.json)

Question (WP2.1/WP5.1): after conditioning on the existing stacker score dp = p1 - p0, do specialist competence, minority confidence, plurality confidence, support or entropy add recovery-vs-destruction information? Leave-language-out logistic on the 4,327 single-correct pairs; cluster-bootstrap 95% CI for the AUROC change over dp-only (.648).

Result: **no.** Every single added feature changes AUROC by -0.001 to 0.000 (all CIs within about +/-0.003; several slightly negative); competence gap + confidence gap together -0.000 [-0.001, +0.001]; all features -0.002 [-0.004, +0.001].
Standalone AUROCs (unfitted, direction as given): conf_gap .627, p1 .617, mean entropy .574, competence_gap .558, minority confidence .551, support .540, plurality confidence .388 (i.e. higher plurality confidence predicts destruction-risk the right way: .61 reversed). On the 1,249 overridden pairs everything is near chance (competence gap .482, minority confidence .559, conf gap .534, dp .555).

Reading: the answers to two WP2.1 questions are (i) historical specialist competence is mildly predictive alone (.56) but fully absorbed by dp, which already uses group competence; (ii) minority confidence adds nothing after conditioning on plurality confidence and dp. Consistent with E31/E32: the information in the three members' cached probabilities is exhausted by dp. This does not say the information is absent in general, only in this feature class for this 3-member pool.
