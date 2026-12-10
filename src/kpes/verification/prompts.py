"""Verification prompts (V1 independent, V2/V3 blind pairwise, V5 re-solve). Letter/Yes-No logit scoring: no generation, deterministic.
Prompts never reveal vote counts or which candidate is the plurality."""
L4 = "ABCD"


def _opts(row):
    return [str(row["option_" + c.lower()]).strip() for c in L4]


def v1(row, cand):
    o = _opts(row)
    return (f"{str(row['question']).strip()}\n\nProposed answer: {o[cand]}\n\n"
            "Is the proposed answer correct? Reply Yes or No.\nAnswer:"), (" Yes", " No")


def v2(row, first, second):
    """Blind pairwise: two anonymised candidates in the given order; score = logit(A) - logit(B)."""
    o = _opts(row)
    return (f"{str(row['question']).strip()}\n\nA. {o[first]}\nB. {o[second]}\n\n"
            "Which of the two answers is correct?\nAnswer:"), (" A", " B")


def v3_orders(a0, a1):
    """Counterbalanced orderings (a0 first, a1 first)."""
    return [(a0, a1), (a1, a0)]


def v5(row):
    """Independent re-solve: the standard 4-option MCQ prompt with no ensemble information."""
    o = _opts(row)
    return str(row["question"]).strip() + "\n" + "\n".join(f"{L}. {x}" for L, x in zip(L4, o)) + "\nAnswer:", tuple(" " + c for c in L4)
