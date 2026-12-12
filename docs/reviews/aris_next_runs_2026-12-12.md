**No remaining local experiment guarantees an 8.5+ paper.** The credible route is a stronger diagnosis paper, with the Llama cascade as a bounded application. The latest log supersedes `final_review.md`: E55 is done; anchor transfer failed twice; WP5 is closed; E54 remains feasibility-only.

Ranked by likely evidential value:

1. **Replicate the diagnosis on genuinely new question templates.**
   **Design:** Before inference, audit overlap and freeze 1,000 MMLU-Pro questions from unseen source questions, stratified by subject; exclude previously inspected material. Use the frozen E55 three-member ensemble, natural scoring, four balanced option rotations, and existing plurality tie-breaking. Report suppression, unavailability, best-single accuracy, and calibrated probability averaging; fit nothing on these items.
   **Frozen rule:** Primary endpoint: suppressed fraction of plurality errors, averaged over rotations. Call “suppression dominates” only if its question-clustered 95% lower bound exceeds .50; otherwise report the estimate without that claim. This is a new diagnostic endpoint, not a replacement programme success criterion.
   **Cost:** **12,000 forward passes maximum**, sequential model loading.
   **Manufacturing risk:** Medium—benchmark and ensemble selection. Freeze both once; retain every subject and outcome.
   **Human:** No annotation needed.

2. **Test E55 singletons on presentations excluded from their selection.**
   **Design:** Keep all 49 selected singletons. Freeze three new, human-written question-wrapper variants, each with four rotations. Preserve question meaning and options; do not select or discard singletons using new outputs. Score the same three members.
   **Frozen rule:** Report separately the originally reliable member’s correctness and plurality suppression on these new presentations. Require simultaneous 97.5% lower bounds above .50 for both to support held-out persistence. Otherwise persistence is unconfirmed. This tests presentation transfer, **not independent-item replication**.
   **Cost:** **1,764 passes maximum**.
   **Manufacturing risk:** Low–medium; wording choices could favour the selected member. Freeze all wrappers before scoring.
   **Human:** One person to check wrapper equivalence; no answer annotation.

3. **Directly audit the unresolved option-position artefact.**
   **Design:** Freeze a language-stratified random sample of 200 E48 items, selected without correctness filtering. Score all 24 option permutations with the original four-member Llama pool, including Phi. Map predictions back to semantic answers. Compare original-order and permutation-averaged suppression accounting.
   **Frozen rule:** Claim quantitative robustness only if the paired 95% CI for the change in suppression share lies entirely within ±5 percentage points. Otherwise report sensitivity or insufficient precision. Also publish each model’s position distribution.
   **Cost:** **19,200 passes maximum**, fewer with exact cache reuse.
   **Manufacturing risk:** Low if all permutations and languages remain.
   **Human:** No.

4. **Turn anchor-transfer failures into a complete boundary analysis.**
   **Design:** Using cached E48/E49 outputs, tabulate Llama/Qwen/Gemma anchor errors rescued by members, correct anchor answers destroyed by aggregation, full-pool headroom, and gate versus random acquisition. Include Mistral’s dev-only exclusion separately. Add measured local latency and peak memory on 100 outcome-blind dev items per deployed configuration.
   **Frozen rule:** Descriptive throughout; no new confirmation or causal explanation. Publish every anchor–dataset cell. Require agreement between compute proxies and measured timing before claiming practical savings.
   **Cost:** Analysis **0 passes**; timing audit **≤2,000 passes**.
   **Manufacturing risk:** Medium—post-hoc storytelling. Label associations explicitly.
   **Human:** No annotators.

**Do NOT run:** another anchor lottery; more gate/threshold searches on consumed confirmations; WP5 revival; E54 matching-rule repairs presented as confirmation; local-LLM judging presented as human validation; further BLEnD repetitions marketed as independent templates; underpowered language-by-language significance fishing. None repairs novelty by producing another favourable cell.