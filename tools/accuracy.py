"""Scalar check for synthetic real binary64 outputs under G0 protocol revision 2."""

import math
from fractions import Fraction


def within_tolerance(observed: float, reference: Fraction) -> bool:
    """Use an exact oracle and inclusive decimal bound, including zero for padding."""
    if type(observed) is not float or not isinstance(reference, Fraction):
        raise TypeError("Expected a binary64 float and an exact Fraction reference")
    if not math.isfinite(observed):
        return False
    return abs(Fraction.from_float(observed) - reference) <= (1 + abs(reference)) / 100_000
