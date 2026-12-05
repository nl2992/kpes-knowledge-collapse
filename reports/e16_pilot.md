# E16 pilot result (2026-12-04): gate failed, full run not authorised
Qwen3-1.7B, greedy, 24 new tokens, strict normalised phrase equality against agreement-supported local-language answers (`reports/e16_protocol.md`). 190 of 200 questions were generated before the 15-minute wall cap (the GPU was shared with other jobs). Outputs: `data/raw/blend/e16_pilot/`.

| Measure | Value | Gate |
|---|---|---|
| Match rate | 8.4% | 10-80%: fail (just below) |
| Truncated at 24 tokens | 38.4% | under 10%: fail |
| Empty | 0% | pass |
| Countries at 0 matches | 7 of 16 (Algeria, Azerbaijan, Ethiopia, North Korea, Northern Nigeria, US, West Java) | none unexplained: fail |
Country match rates range 0 to .42 (UK .42, China .23).

Reading a sample of 14 generations: the model often restates the question instead of answering (Azerbaijani, Persian, Assamese, Greek, Indonesian cases), some answers are full sentences containing the right kind of phrase ("... es Universal Studios"), and several are plausible but not in the annotated list. Strict equality cannot credit sentence answers, and the prompt does not enforce a bare answer. The manual audit (human step) has not been done.

Consequences: (1) the pilot validates mechanics only; (2) the matching rule and prompt need revision before any full run: a few-shot prompt with bare-answer examples in the question's language, a larger token cap with a stop at the first newline, and a pre-registered containment rule checked against the manual audit; (3) a one-model small-LM pilot cannot say whether the five-model design yields enough reliable singletons, and with this match rate it probably would not for the smallest models. The E16 full run stays unauthorised.
