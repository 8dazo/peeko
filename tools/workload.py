"""Strict v1 synthetic workload selection and static resource accounting."""

import json
from dataclasses import dataclass

from tools.fixtures import Spec, suite

LIMITS = ("input_bytes", "outputs", "products")


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate workload field")
        result[key] = value
    return result


@dataclass(frozen=True)
class Workload:
    fixture: str
    specs: tuple[Spec, ...]
    max_input_bytes: int
    max_outputs: int
    max_products: int

    def plan(self):
        required = {
            "input_bytes": sum(8 * (s.batch * s.dimension + s.dimension + 1) for s in self.specs),
            "outputs": sum(s.batch for s in self.specs),
            "products": sum(s.batch * s.dimension for s in self.specs),
        }
        limits = {key: getattr(self, "max_" + key) for key in LIMITS}
        exceeded = [key for key in LIMITS if required[key] > limits[key]]
        return {
            "fixture": self.fixture, "fixture_count": len(self.specs),
            "operation": "synthetic_affine", "accuracy": "g0-real-v2",
            "required": required, "limits": limits, "exceeded": exceeded,
        }


def parse_workload(raw: bytes) -> Workload:
    """Only select existing catalogue entries. The JSON cannot name files or code."""
    if len(raw) > 4096:
        raise ValueError("Workload too large")
    data = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique)
    if type(data) is not dict or data.keys() != {"version", "operation", "fixture", "policy"}:
        raise ValueError("Invalid workload fields")
    if type(data["version"]) is not int or data["version"] != 1 or data["operation"] != "synthetic_affine":
        raise ValueError("Unsupported workload")
    policy = data["policy"]
    keys = {"max_" + key for key in LIMITS}
    if type(policy) is not dict or policy.keys() != keys | {"accuracy"} or policy["accuracy"] != "g0-real-v2":
        raise ValueError("Unsupported policy")
    if any(type(policy[k]) is not int or not 1 <= policy[k] <= 2**63 - 1 for k in keys):
        raise ValueError("Invalid resource limit")
    fixture = data["fixture"]
    specs = tuple(s for s in suite() if fixture == "suite" or s.fixture_id == fixture)
    if not specs:
        raise ValueError("Unknown fixture")
    return Workload(fixture, specs, **{key: policy[key] for key in keys})
