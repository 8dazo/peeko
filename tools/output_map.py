"""Validate ordered synthetic real slots against an independent logical layout."""

from dataclasses import dataclass
from fractions import Fraction

from tools.accuracy import within_tolerance


@dataclass(frozen=True)
class OutputMap:
    slot_count: int
    output_slots: tuple[int, ...]  # Indexed by logical output row.
    unused_slots: tuple[int, ...]

    def __post_init__(self):
        if type(self.slot_count) is not int or self.slot_count <= 0:
            raise ValueError("Expected a positive slot count")
        if type(self.output_slots) is not tuple or type(self.unused_slots) is not tuple:
            raise TypeError("Slot declarations must be tuples")
        if not self.output_slots or len(self.output_slots) + len(self.unused_slots) != self.slot_count:
            raise ValueError("Expected outputs and padding to cover the declared length")
        slots = self.output_slots + self.unused_slots
        if any(type(i) is not int or not 0 <= i < self.slot_count for i in slots):
            raise ValueError("Invalid slot index")
        if len(set(slots)) != self.slot_count:
            raise ValueError("Duplicate or overlapping slots")

    @classmethod
    def synthetic(cls, rows: int, layout: str = "trailing"):
        """Local test layouts only. Saved v1 exports always use trailing padding."""
        if type(rows) is not int or not 1 <= rows <= 1024:
            raise ValueError("Invalid synthetic row count")
        if layout == "trailing":
            return cls(rows + 1, tuple(range(rows)), (rows,))
        if layout == "interleaved":
            return cls(2 * rows, tuple(range(0, 2 * rows, 2)), tuple(range(1, 2 * rows, 2)))
        if layout == "reversed":
            return cls(rows + 1, tuple(range(rows, 0, -1)), (0,))
        raise ValueError("Unknown synthetic layout")

    def validate(self, observations: list[tuple[int, float]], references: tuple[Fraction, ...]) -> None:
        """Raise on the first malformed entry or inaccurate value. Never echo values."""
        if type(observations) is not list or type(references) is not tuple:
            raise TypeError("Expected an ordered observation list and reference tuple")
        if len(references) != len(self.output_slots):
            raise ValueError("Reference count does not match the output map")
        if len(observations) != self.slot_count:
            raise ValueError("Observation count does not match the declared length")
        expected = [Fraction(0)] * self.slot_count
        for slot, reference in zip(self.output_slots, references, strict=True):
            if not isinstance(reference, Fraction):
                raise TypeError("Expected exact rational references")
            expected[slot] = reference
        for i, entry in enumerate(observations):
            if type(entry) is not tuple or len(entry) != 2:
                raise ValueError("Expected a slot and value pair")
            slot, value = entry
            if type(slot) is not int or slot != i:
                raise ValueError(f"Expected slot {i} in physical order")
            if not within_tolerance(value, expected[i]):
                raise ValueError(f"Nonfinite or inaccurate value at slot {i}")
