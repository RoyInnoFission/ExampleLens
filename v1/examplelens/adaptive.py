"""A single proposal per step, using only the input and prior contrast flags."""
import numpy as np

from .model_trial import task
from .transfer import OPS


def propose(vector, history, feedback=True):
    """history contains one set of successful operations per previous matrix."""
    step = len(history)
    if step >= 4 or any(set(h) - set(OPS) for h in history):
        raise ValueError("Unexpected feedback or exhausted budget")
    row, alphabet = task(vector)
    n, s = len(row), alphabet[3]
    if not 1 <= len(vector) <= 8 or not np.isfinite(vector).all():
        raise ValueError("Expected a finite vector of length 1 to 8")
    m = np.zeros((n, n), dtype=float)
    m[0] = row
    remaining = set(OPS).difference(*history) - {"count"}
    if step == 0:
        # At n >= 3, a high constant row and a zero row force mixed columns.
        if n >= 3:
            m[1] = s
            reason = "high and zero rows"
        else:
            # Reverse truth of the off-diagonal cell and use opposite truth
            # on the diagonal to show both existential and universal reductions.
            a, b = row
            m[1] = [0 if b else s, 0 if a else s]
            reason = "two by two truth contrast"
    elif step == 3:
        m[1:] = 1
        m[1:, 0] = 2
        m[-1, 0] = np.nan
        reason = "common missing-value trial"
    elif feedback and remaining:
        if "min" in remaining:
            m[1:] = s
            m[1:, 0] = -s
            reason = "lower the first column"
        elif "max" in remaining:
            m[1:] = -s
            m[1:, 0] = s
            reason = "raise the first column"
        elif "nunique" in remaining:
            m[1:] = s
            reason = "repeat an out-of-range value"
        elif remaining & {"any", "all"}:
            m[1:] = s
            m[1, 0] = 0 if row[1] else s
            m[1, 1] = 0 if row[0] else s
            reason = "separate truth values"
        else:
            m[1:] = -s if step == 1 else s
            m[1:, 0] = 1
            reason = "vary the first column"
    else:
        # The open-loop ablation always uses this branch on trials two and three.
        m[1:] = s if step == 1 else -s
        reason = "fixed positive" if step == 1 else "fixed negative"
    return m, reason
