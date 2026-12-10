"""Override policy: plurality unless evidence says override. Simple rules first."""
import numpy as np


def override_threshold(score, tau):
    """Override where verifier evidence score > tau."""
    return np.asarray(score) > tau


def net_gain(override, rec, des, n_total):
    """(R - D) / N counting only overridden items. rec/des: boolean arrays per pair; n_total: all items in population."""
    o = np.asarray(override, bool)
    R = int((o & np.asarray(rec)).sum()); D = int((o & np.asarray(des)).sum())
    return {"R": R, "D": D, "net": (R - D) / n_total}
