No wrong numerical values found: the section matches all four JSON files after rounding. Two implementation defects and one attribution issue:

- **R4p calibration predictions are not fully cross-fitted.** [retention.py:137](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/src/kpes/retention.py:137) splits folds after temperatures and group competence have been fitted on all calibration labels. Held-out calibration labels therefore influence features used to tune `tau`. This is internal calibration leakage; it does **not** expose INCLUDE test labels.

- **Success checks use the wrong confidence level.** [e24_analysis.py:29](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/experiments/e24_analysis.py:29) computes 97.5% primary intervals, which lines 35–36 use for pass/fail. [e24_protocol.md:9](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/reports/e24_protocol.md:9) specifies 95%. The paper correctly quotes the separately computed 95% intervals. Neither criterion’s failure changes here.

- **Recovery counts have an unclear comparator.** [main.tex:289](C:/Users/nigel/Desktop/ACL-27/kpes-knowledge-collapse/paper/main.tex:289) places “164 recovered, 142 destroyed” immediately after the comparison with group competence. Those counts are versus **plurality**; name that comparator explicitly.

No test-to-fitting leakage or probability/candidate alignment error found in the reviewed paths.