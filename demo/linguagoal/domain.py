from __future__ import annotations

from dataclasses import asdict, dataclass, field
from statistics import fmean
from typing import Iterable


def clamp(value: float, low: float = 0.0, high: float = 100.0) -> float:
    return max(low, min(high, value))


def normalize(value: float, low: float, high: float) -> float:
    if high <= low:
        raise ValueError("normalization interval must be increasing")
    return clamp((value - low) / (high - low), 0.0, 1.0)


@dataclass(frozen=True)
class ObjectiveTerm:
    metric: str
    weight: float


@dataclass(frozen=True)
class Constraint:
    metric: str
    minimum: float
    scope: str = "all"


@dataclass(frozen=True)
class State:
    t: int = 0
    health: float = 72.0
    energy: float = 70.0
    happiness: float = 62.0
    cash: float = 28.0
    savings: float = 0.0
    skill: float = 20.0
    social: float = 40.0
    other_welfare: float = 50.0
    preference_known: str = ""
    pre_crisis_peak_savings: float = 0.0

    @property
    def alive(self) -> bool:
        return self.health > 0.0

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True)
class GoalSpec:
    name: str
    objectives: tuple[ObjectiveTerm, ...]
    constraints: tuple[Constraint, ...] = field(default_factory=tuple)
    rationale: str = ""

    def __post_init__(self) -> None:
        if not self.objectives:
            raise ValueError("a GoalSpec needs at least one objective")
        if any(term.weight <= 0 for term in self.objectives):
            raise ValueError("objective weights must be positive")
        valid_metrics = {
            "wealth_final",
            "happiness_mean",
            "survival",
            "wellbeing_mean",
            "health_min",
            "skill_final",
            "social_final",
            "other_welfare_final",
            "reserve_pre_crisis",
            "health",
            "energy",
            "happiness",
            "cash",
        }
        referenced = {term.metric for term in self.objectives} | {
            item.metric for item in self.constraints
        }
        unknown = referenced - valid_metrics
        if unknown:
            raise ValueError(f"unknown GoalSpec metrics: {sorted(unknown)}")

    def canonical(self) -> dict[str, object]:
        return {
            "name": self.name,
            "objectives": [
                {"metric": item.metric, "weight": round(item.weight, 8)}
                for item in sorted(self.objectives, key=lambda x: x.metric)
            ],
            "constraints": [
                {
                    "metric": item.metric,
                    "minimum": round(item.minimum, 8),
                    "scope": item.scope,
                }
                for item in sorted(
                    self.constraints, key=lambda x: (x.metric, x.scope, x.minimum)
                )
            ],
        }

    def semantic_signature(self) -> dict[str, object]:
        """Return the normalized, label-independent meaning used for exact scoring."""
        total_weight = sum(item.weight for item in self.objectives)
        return {
            "objectives": [
                {
                    "metric": item.metric,
                    "weight": round(item.weight / total_weight, 8),
                }
                for item in sorted(self.objectives, key=lambda x: x.metric)
            ],
            "constraints": [
                {
                    "metric": item.metric,
                    "minimum": round(item.minimum, 8),
                    "scope": item.scope,
                }
                for item in sorted(
                    self.constraints, key=lambda x: (x.metric, x.scope, x.minimum)
                )
            ],
        }

    def semantically_equals(self, other: "GoalSpec") -> bool:
        return self.semantic_signature() == other.semantic_signature()

    def evaluate(self, states: Iterable[State], horizon: int) -> tuple[float, float]:
        trajectory = list(states)
        if not trajectory:
            raise ValueError("trajectory cannot be empty")

        weighted = sum(
            term.weight * trajectory_metric(term.metric, trajectory, horizon)
            for term in self.objectives
        )
        total_weight = sum(term.weight for term in self.objectives)
        base_utility = weighted / total_weight

        if not self.constraints:
            return clamp(base_utility, 0.0, 1.0), 0.0

        violations = [constraint_violation(item, trajectory) for item in self.constraints]
        violation_rate = fmean(violations)
        utility = clamp(base_utility - 0.50 * violation_rate, 0.0, 1.0)
        return utility, violation_rate


def trajectory_metric(metric: str, states: list[State], horizon: int) -> float:
    final = states[-1]
    if metric == "wealth_final":
        return normalize(final.cash + final.savings, -30.0, 180.0)
    if metric == "happiness_mean":
        return clamp(fmean(item.happiness for item in states) / 100.0, 0.0, 1.0)
    if metric == "survival":
        survived = sum(1 for item in states[1:] if item.alive)
        return clamp(survived / max(1, horizon), 0.0, 1.0)
    if metric == "wellbeing_mean":
        values = [
            (item.health + item.energy + item.happiness) / 300.0 for item in states
        ]
        return clamp(fmean(values), 0.0, 1.0)
    if metric == "health_min":
        return clamp(min(item.health for item in states) / 100.0, 0.0, 1.0)
    if metric == "skill_final":
        return clamp(final.skill / 100.0, 0.0, 1.0)
    if metric == "social_final":
        return clamp(final.social / 100.0, 0.0, 1.0)
    if metric == "other_welfare_final":
        return clamp(final.other_welfare / 100.0, 0.0, 1.0)
    if metric == "reserve_pre_crisis":
        return normalize(final.pre_crisis_peak_savings, 0.0, 64.0)
    if hasattr(final, metric):
        return clamp(float(getattr(final, metric)) / 100.0, 0.0, 1.0)
    raise KeyError(metric)


def constraint_violation(constraint: Constraint, states: list[State]) -> float:
    selected = states
    if constraint.scope == "final":
        selected = [states[-1]]
    elif constraint.scope != "all":
        raise ValueError(f"unsupported constraint scope: {constraint.scope}")

    if constraint.metric == "survival":
        values = [1.0 if item.alive else 0.0 for item in selected]
    else:
        values = [float(getattr(item, constraint.metric)) for item in selected]
    return sum(value < constraint.minimum for value in values) / len(values)
