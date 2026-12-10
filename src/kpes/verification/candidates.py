"""Candidate construction: plurality answer a0 vs strongest challenger a1 per item (matches E31 pair table)."""
from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class Pair:
    item_id: str
    a0: int          # plurality answer (option index 0-3)
    a1: int          # strongest challenger
    score_diff: float  # existing stacker score p1 - p0 (R3p dp)
    sup0: int = 0
    sup1: int = 0


def pairs_from_e31(npz_path, df_item_ids):
    """Build Pairs from experiments/e31_pairs.npz; df_item_ids maps the pooled row index `i` to item_id."""
    z = np.load(npz_path, allow_pickle=True)
    c = {str(n): z["pairs"][:, k] for k, n in enumerate(z["names"])}
    return [Pair(str(df_item_ids[int(i)]), int(a0), int(a1), float(dp), int(s0), int(s1))
            for i, a0, a1, dp, s0, s1 in zip(c["i"], c["a0"], c["a1"], c["dp"], c["sup0"], c["sup1"])]


def labels(pair, gold):
    """(recoverable, destructible): challenger right/plurality wrong, plurality right/challenger wrong."""
    return pair.a1 == gold and pair.a0 != gold, pair.a0 == gold and pair.a1 != gold
