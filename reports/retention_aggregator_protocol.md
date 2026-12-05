# Retention-aware aggregator protocol (draft v1, 2026-12-04; not frozen: Codex review pending, quota resets Dec 5 02:29)

## Question
Does weighting members by an estimate of how reliably they answer a given item recover suppressed answers beyond competence weighting, at equal cost?

## Data and splits (frozen counts)
BLEnD multiple-choice items from the e12 manifest, the five cached models, k = 3 frozen ensembles. Split by template into calibration (the e12 calibration set, 1,592 items as already used) and an untouched evaluation set (the e12 test split, 3,489 items). The E14 640-item sample lies inside the test split and is not used for fitting.

## Reliability labels (calibration only)
Needed: per-member, per-item reliability from 12 presentations (4 rotations x 3 prompts) as in E14. Plan: score a 600-item calibration sample (stratified by country, at most 3 per template, seed 20261208) with the five models, 600 x 12 x 5 = 36,000 local forward passes (cap; no other runs). Label s_mq = fraction of 12 presentations correct.

## Aggregator
Weight of member m on item q: w_mq = p_hat_mq, a logistic regression on calibration items predicting s_mq >= 10/12 from features available at test time for a single presentation: member's top-letter softmax margin, member's calibration accuracy, country-level member accuracy (shrunk, tau = 20), agreement count with the other members. No template-specific features (held-out templates have none). Vote = argmax over options of sum of weights, with at most 1/2 of total weight from one model family; ties broken by calibration accuracy as in E14.
Baselines (same members, same single call each): plurality, competence weighting (e12 country scores), Dawid-Skene, best single model.

## Outcomes and rules (frozen)
Primary: macro-country plurality-error recovery = share of suppressed items (a member right, plurality wrong) that the aggregator answers correctly, minus the same share for competence weighting, paired template-cluster bootstrap (2,000 reps, seed 20261209), 97.5% interval; supported if lower bound > 0. Safety: paired change in overall accuracy versus plurality; lower bound must be above -1 point. Everything else secondary.
Honest prior: five aggregator families recovered 38-41% on LRB flagship and none beat the best single model; a large gain is not expected.

## Budget
36,000 forward passes for labels, local GPU only; no API calls; abort on any failure; no model run before the protocol is Codex-reviewed and frozen.
