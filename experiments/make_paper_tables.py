"""Generate appendix LaTeX tables for paper/ from tracked summary JSONs (no hand-typed numbers).
Writes paper/tables_appendix.tex and paper/tables_dfpe.tex (from e66_dfpe.json)."""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "paper" / "tables_appendix.tex"


def ci(g):
    return f"{g['gap']*100:+.1f} {{\\scriptsize[{g['lo']*100:+.1f}, {g['hi']*100:+.1f}]}}".replace("-", "$-$").replace("+", "+")


lines = []
# --- E5 (HELM, natural sampling): worst-group coverage by method
e5 = json.load(open(HERE / "e05_summary.json"))
sc = json.load(open(HERE / "shared_ci_e02_e05.json"))["E5"]["natural"]
lines += [r"\begin{table*}[t]", r"\centering\footnotesize", r"\setlength{\tabcolsep}{4pt}",
          r"\begin{tabular}{rr cccccc c}", r"\toprule",
          r"$n_{\mathrm{cal}}$ & $k$ & KPES-2 & KPES-3 & blend & pairwise-div. & greedy cov. & top-$k$ & KPES-2 $-$ pairwise-div. \\", r"\midrule"]
for n in ("50", "100", "250", "1000"):
    for k in ("3", "5", "8"):
        t = e5["table"]["natural"][n][k]
        vals = " & ".join(f"{t[m]['cov_worst']:.3f}" for m in ("kpes2", "kpes3", "kpes2_blend", "pairwise_diverse", "greedy_coverage", "topk_accuracy"))
        lines.append(f"{n} & {k} & {vals} & {ci(sc[n][k]['kpes2_minus_pairwise_diverse'])} \\\\")
lines += [r"\bottomrule", r"\end{tabular}",
          r"\caption{Scarce calibration on HELM MMLU (E5, natural subject proportions, 50 replicates), giving worst-subject oracle coverage on the full test split. The last column is the shared-question bootstrap 95\% CI (points).}",
          r"\label{tab:e5}", r"\end{table*}", ""]

# --- suppression types by format (k = 8, top-k + plurality)
lines += [r"\begin{table*}[t]", r"\centering\footnotesize", r"\begin{tabular}{llccc}", r"\toprule",
          r"pool & format & outvoted & fragmented & tie lost \\", r"\midrule"]
for sfx, name in (("", "HELM"), ("_llmrouterbench", "LRB small"), ("_llmrouterbench_flagship", "LRB flagship")):
    st = json.load(open(HERE / f"e08_summary{sfx}.json"))["suppression_types"]["8"]["topk_accuracy"]["by_format"]
    for fmt, v in st.items():
        if v["n_supp"] < 20:
            continue
        lines.append(f"{name} & {fmt.replace('_', ' ')} (n={v['n_supp']}) & {v['outvoted']*100:.0f}\\% & {v['fragmented']*100:.0f}\\% & {v['tie_lost']*100:.0f}\\% \\\\")
lines += [r"\bottomrule", r"\end{tabular}",
          r"\caption{Why plurality suppresses a correct answer (top-$k$, $k{=}8$, pooled over seeds; formats with $\ge$20 suppressed questions). Outvoted means a wrong answer beats all correct members together, fragmented means correct members are split over distinct strings, and tie lost means the best correct string ties the winner.}",
          r"\label{tab:types}", r"\end{table*}", ""]

# --- named contrasts, all pools, k = 5 and 8
lines += [r"\begin{table*}[t]", r"\centering\footnotesize", r"\resizebox{\textwidth}{!}{%", r"\begin{tabular}{llr ccc}", r"\toprule",
          r"pool & ensemble + aggregator & $k$ & $\Delta$ overall vs top-$k$+plur. & $\Delta$ worst vs top-$k$+plur. & $\Delta$ overall vs best single \\", r"\midrule"]
for sfx, name in (("", "HELM"), ("_llmrouterbench", "LRB small"), ("_llmrouterbench_flagship", "LRB flagship")):
    nc = json.load(open(HERE / f"e08_summary{sfx}.json"))["named_contrasts"]
    for k in ("5", "8"):
        for c, v in nc[k].items():
            if c.startswith(("best_single", "pool_routing")):
                continue
            lines.append(f"{name} & {c.replace('_', ' ').replace('+', ' + ')} & {k} & {ci(v['overall_vs_ref'])} & {ci(v['worst_vs_ref'])} & {ci(v['overall_vs_best_single'])} \\\\")
    lines.append(r"\midrule")
lines[-1] = r"\bottomrule"
lines += [r"\end{tabular}}",
          r"\caption{All pre-named aggregation contrasts (E8), points, shared-question bootstrap 95\% CIs.}",
          r"\label{tab:named}", r"\end{table*}"]
OUT.write_text("\n".join(lines), encoding="utf-8")
print("wrote", OUT)

# DFPE reimplementation (E66) -> tables_dfpe.tex
e66 = json.load(open(HERE / "e66_dfpe.json"))
POOLS = ("llmrouterbench", "llmrouterbench_flagship")


def cell(pool, key):
    a = 100 * e66[pool]["accuracy"][key]["est"]
    return f"{a:.1f}"


rows = [r"\begin{table}[t]", r"\centering\small", r"\begin{tabular}{lrr}", r"\toprule", r"method & small & frontier \\", r"\midrule"]
for label, key in (("best single model", "best_single"), ("plurality, whole pool", "all_plurality"), ("plurality, top 8", "top8_plurality"),
                   ("subject-exp, top 8", "top8_subject_exp"), ("subject-exp, whole pool", "all_subject_exp"),
                   ("DFPE, main setting", "dfpe_main"), ("DFPE, balanced setting", "dfpe_balanced")):
    rows.append(f"{label} & {cell(POOLS[0], key)} & {cell(POOLS[1], key)} \\\\")
rows += [r"\bottomrule", r"\end{tabular}",
         r"\caption{DFPE reimplementation on the two LRB pools, reporting test accuracy (\%) as the mean over 5 splits. Subject-exp weights each model by $e^{5\,\mathrm{acc}}$ for its dataset accuracy; in the top-8 row that accuracy is shrunk toward overall accuracy ($\\tau{=}20$).}",
         r"\label{tab:dfpe}", r"\end{table}", ""]
(HERE.parent / "paper" / "tables_dfpe.tex").write_text("\n".join(rows), encoding="utf-8")
