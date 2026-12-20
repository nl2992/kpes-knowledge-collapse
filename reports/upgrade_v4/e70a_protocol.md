# E70A protocol (frozen 2026-12-20, before any E70A number was computed)

Question. When free-form BLEnD answers (E54 generations, E65 human judgments) are aggregated by meaning classes instead of exact strings, how much of the suppression term is a string-matching artefact, and how much remains?

Data. The 280 E65 items with five open-weight models and the adjudicated E65 labels (primary rule, unsure counts as wrong). No new model calls.

Vote-class definitions (plurality over classes, ties to the first model in the E54 tie order, a class is correct if the answer of its highest-ordered member is correct, the representative rule; the any-member rule is reported as a sensitivity).
V0 exact string (the E54 rule).
V1 normalised string (lower case, Unicode accents stripped, punctuation and articles removed, whitespace collapsed).
V2 automatic cluster without gold. Two normalised answers join one class if token containment (shared tokens over the smaller token set) is at least 0.6 or character-trigram Jaccard is at least 0.5; transitive closure within a question.
V3 human grouping from E65 (two answers share a class only if both annotators gave the same group number).
V4 oracle class: every answer judged correct forms one class and incorrect answers keep their string class (upper bound, uses gold).

Quantities per ensemble (all5, small3, strong2). Coverage, plurality accuracy, suppression count, suppression share of error. Interval is the E54 template-cluster bootstrap (2,000 draws).

Success (lenient, fixed now). E70A-a V2 recovers at least 25 percent of the V0-to-V4 plurality gap on all5 without gold. E70A-b V3 or V2 leaves a suppression term of at least 10 percent of error on all5 (the term remains after semantic aggregation). Either outcome is reported. A result that the term disappears under V3 and V4 moves the paper's claim for free-form tasks to string-matching sensitivity.
