"""Strict synthetic workload selection and static resource accounting."""

import json
from dataclasses import dataclass

from tools.fixtures import Spec, suite

LIMITS = ("input_bytes", "outputs", "products")
V2_LIMITS = LIMITS + ("fixtures", "dimension", "batch", "fixture_bytes")


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON field")
        result[key] = value
    return result


def _reject_number(value):
    raise ValueError("Only integers are allowed")


def strict_json(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=_unique,
                      parse_float=_reject_number, parse_constant=_reject_number)


def input_bytes(spec):
    return 8 * (spec.batch * spec.dimension + spec.dimension + 1)


@dataclass(frozen=True)
class Workload:
    fixture: str
    specs: tuple[Spec, ...]
    version: int
    limits: tuple[tuple[str, int], ...]
    require_suite: bool

    def plan(self):
        required = {
            "input_bytes": sum(input_bytes(s) for s in self.specs),
            "outputs": sum(s.batch for s in self.specs),
            "products": sum(s.batch * s.dimension for s in self.specs),
        }
        limits = dict(self.limits)
        plan = {
            "fixture": self.fixture, "fixture_count": len(self.specs),
            "operation": "synthetic_affine", "accuracy": "g0-real-v2",
            "required": required, "limits": limits,
        }
        if self.version == 2:
            required.update(fixtures=len(self.specs), dimension=max(s.dimension for s in self.specs),
                            batch=max(s.batch for s in self.specs),
                            fixture_bytes=max(input_bytes(s) for s in self.specs))
            plan["require_suite"] = self.require_suite
            plan["scope_allowed"] = not self.require_suite or self.fixture == "suite"
            plan["remaining"] = {key: limit - required[key] for key, limit in self.limits}
        plan["exceeded"] = [key for key, limit in self.limits if required[key] > limit]
        return plan


def parse_workload(raw: bytes) -> Workload:
    """Only select existing catalogue entries. The JSON cannot name files or code."""
    if len(raw) > 4096:
        raise ValueError("Workload too large")
    data = strict_json(raw)
    if type(data) is not dict or data.keys() != {"version", "operation", "fixture", "policy"}:
        raise ValueError("Invalid workload fields")
    version = data["version"]
    if type(version) is not int or version not in (1, 2) or data["operation"] != "synthetic_affine":
        raise ValueError("Unsupported workload")
    policy = data["policy"]
    metrics = LIMITS if version == 1 else V2_LIMITS
    keys = {"max_" + key for key in metrics} | {"accuracy"}
    if version == 2:
        keys.add("require_suite")
    if type(policy) is not dict or policy.keys() != keys or policy["accuracy"] != "g0-real-v2":
        raise ValueError("Unsupported policy")
    limits = tuple((key, policy["max_" + key]) for key in metrics)
    if any(type(value) is not int or not 1 <= value <= 2**63 - 1 for _, value in limits):
        raise ValueError("Invalid resource limit")
    require_suite = policy.get("require_suite", False)
    if type(require_suite) is not bool:
        raise ValueError("Invalid coverage policy")
    fixture = data["fixture"]
    specs = tuple(s for s in suite() if fixture == "suite" or s.fixture_id == fixture)
    if not specs:
        raise ValueError("Unknown fixture")
    return Workload(fixture, specs, version, limits, require_suite)
