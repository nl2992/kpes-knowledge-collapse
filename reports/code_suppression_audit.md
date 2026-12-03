# Code suppression audit, 2026-12-03

Script: `experiments/e11_code_ast_audit.py`; output `experiments/e11_code_ast_audit.json`. Top-8 by overall accuracy, all questions, plurality; code datasets are humaneval, mbpp, livecodebench. Nothing is executed: programs are parsed (`ast.parse`) and grouped by a normalised syntax tree (imports, docstrings and positions removed; empty or unparseable output is never merged into a shared answer).

| Pool | Grouping | Accuracy | Unavailable | Suppressed | Suppressed share of error | Merged groups | Mixed-correctness merges | Questions with all answers distinct |
|---|---|---|---|---|---|---|---|---|
| Flagship (livecodebench only, n=1,055) | exact text | .864 | .082 | .054 | 40% | 49 | 0 | 96% |
| Flagship | syntax tree | .864 | .082 | .054 | 40% | 137 | 0 | 90% |
| Small pool (humaneval 164, mbpp 974, livecodebench 1,055) | exact text | .509 | .153 | .338 | 69% | 1,492 | 1 | 49% |
| Small pool | syntax tree | .510 | .153 | .337 | 69% | 1,575 | 1 | 47% |

Per dataset (small pool, suppressed rate): humaneval .585 / .579, mbpp .572 / .570, livecodebench .084 / .085 (exact / syntax tree).

Reading: formatting, comments, docstrings and import preludes do not explain the code suppression. Programs are mostly all distinct, so plurality falls back to the tie-break (the best-calibrated member), which is why humaneval and mbpp show 57 to 59% suppression with only 9 to 12% unavailable. The measured quantity there is the failure of text agreement as a voting signal, not outvoting by a shared wrong answer.

A first version of the normaliser turned empty outputs into a non-empty tree dump, so failed outputs counted as a shared answer and plurality accuracy fell (flagship .864 to .796). That bug is fixed and the numbers above are from the corrected run.

## Not done: behavioural equivalence

Executing the programs would test whether differently written programs behave the same (functional agreement as the voting signal). It was not run here because it means executing model-generated code from a downloaded archive, and the records lack hidden tests anyway (HumanEval and LiveCodeBench ship none; MBPP gives three visible asserts). To do it yourself, in a container or VM without network access:
1. For MBPP, parse the three visible asserts into call inputs; for HumanEval, the docstring examples; for LiveCodeBench, the sample stdin in the prompt.
2. Run each of the eight members' programs on those inputs with CPU, memory and wall-clock limits; record outputs.
3. Group members by output vector, recompute plurality, unavailable and suppressed on the same questions and the same top-8 sets, and compare with the table above.
Treat results on visible tests as a proxy: they under-separate programs that differ on hidden cases.
