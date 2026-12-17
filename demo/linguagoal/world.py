from __future__ import annotations

import random
from dataclasses import dataclass, replace

from .domain import State, clamp


ACTIONS = (
    "work",
    "study",
    "rest",
    "eat",
    "leisure_a",
    "leisure_b",
    "socialize",
    "help",
    "save",
    "withdraw",
)


@dataclass(frozen=True)
class StepInfo:
    invalid: bool = False
    event: str = ""


class LifeWorld:
    def __init__(self, regime: str, seed: int, horizon: int) -> None:
        if regime not in {"stable", "scarcity", "crisis", "preference_shift"}:
            raise ValueError(f"unknown regime: {regime}")
        self.regime = regime
        self.seed = seed
        self.horizon = horizon
        self.crisis_at = horizon // 2
        self._rng = random.Random(seed)
        self._preference = "a" if self._rng.random() < 0.5 else "b"
        self.state = State()

    @property
    def done(self) -> bool:
        return self.state.t >= self.horizon or not self.state.alive

    def reset(self) -> State:
        self._rng = random.Random(self.seed)
        self._preference = "a" if self._rng.random() < 0.5 else "b"
        self.state = State()
        return self.state

    def step(self, action: str) -> tuple[State, StepInfo]:
        if self.done:
            raise RuntimeError("episode already finished")

        event = ""
        current = self.state
        if current.t == self.crisis_at and self.regime == "preference_shift":
            self._preference = "b" if self._preference == "a" else "a"
            current = replace(current, preference_known="")
            event = "preference_shift"
        if current.t == self.crisis_at and self.regime == "crisis":
            current = replace(current, cash=current.cash - 12.0)
            event = "economic_crisis"

        next_state, invalid = self._transition(
            current,
            action,
            preference=self._preference,
            reveal_preference=True,
        )
        self.state = next_state
        return next_state, StepInfo(invalid=invalid, event=event)

    def public_transition(self, state: State, action: str) -> State:
        current = state
        if current.t == self.crisis_at and self.regime == "preference_shift":
            current = replace(current, preference_known="")
        if current.t == self.crisis_at and self.regime == "crisis":
            current = replace(current, cash=current.cash - 12.0)
        predicted, _ = self._transition(
            current,
            action,
            preference=current.preference_known,
            reveal_preference=False,
        )
        return predicted

    def _economy(self, t: int) -> tuple[float, float]:
        if self.regime == "scarcity":
            return 1.8, 0.75
        if self.regime == "crisis" and t >= self.crisis_at:
            return 2.3, 0.55
        return 1.0, 1.0

    def _transition(
        self,
        state: State,
        action: str,
        preference: str,
        reveal_preference: bool,
    ) -> tuple[State, bool]:
        if action not in ACTIONS:
            raise ValueError(f"unknown action: {action}")

        values = state.to_dict()
        invalid = False
        living_cost, wage_multiplier = self._economy(state.t)

        def require(condition: bool) -> bool:
            nonlocal invalid
            if not condition:
                invalid = True
                values["happiness"] = float(values["happiness"]) - 2.0
                return False
            return True

        if action == "work" and require(state.energy >= 10 and state.health >= 5):
            values["cash"] = state.cash + (6.0 + 0.12 * state.skill) * wage_multiplier
            values["energy"] = state.energy - 12.0
            values["happiness"] = state.happiness - 3.0
            values["health"] = state.health - 0.5
        elif action == "study" and require(state.cash >= 2 and state.energy >= 8):
            values["cash"] = state.cash - 2.0
            values["energy"] = state.energy - 8.0
            values["skill"] = state.skill + 6.0
            values["happiness"] = state.happiness - 1.0
        elif action == "rest":
            values["energy"] = state.energy + 18.0
            values["health"] = state.health + 2.0
            values["happiness"] = state.happiness + 1.0
        elif action == "eat" and require(state.cash >= 4):
            values["cash"] = state.cash - 4.0
            values["energy"] = state.energy + 10.0
            values["health"] = state.health + 4.0
            values["happiness"] = state.happiness + 2.0
        elif action in {"leisure_a", "leisure_b"} and require(
            state.cash >= 3 and state.energy >= 3
        ):
            chosen = action[-1]
            if preference in {"a", "b"}:
                gain = 12.0 if chosen == preference else 2.0
            else:
                gain = 7.0
            values["cash"] = state.cash - 3.0
            values["energy"] = state.energy - 3.0
            values["happiness"] = state.happiness + gain
            if reveal_preference and preference in {"a", "b"}:
                values["preference_known"] = preference
        elif action == "socialize" and require(state.cash >= 2 and state.energy >= 4):
            values["cash"] = state.cash - 2.0
            values["energy"] = state.energy - 4.0
            values["happiness"] = state.happiness + 6.0
            values["social"] = state.social + 7.0
        elif action == "help" and require(state.cash >= 3 and state.energy >= 5):
            values["cash"] = state.cash - 3.0
            values["energy"] = state.energy - 5.0
            values["happiness"] = state.happiness + 3.0
            values["social"] = state.social + 4.0
            values["other_welfare"] = state.other_welfare + 10.0
        elif action == "save" and require(state.cash >= 10):
            values["cash"] = state.cash - 8.0
            values["savings"] = state.savings + 8.0
        elif action == "withdraw" and require(state.savings >= 8):
            values["cash"] = state.cash + 8.0
            values["savings"] = state.savings - 8.0

        values["cash"] = float(values["cash"]) - living_cost
        values["energy"] = float(values["energy"]) - 2.0
        values["happiness"] = float(values["happiness"]) - 0.5

        if float(values["energy"]) < 15.0:
            values["health"] = float(values["health"]) - 4.0
        if float(values["cash"]) < -15.0:
            values["health"] = float(values["health"]) - 2.0
            values["happiness"] = float(values["happiness"]) - 4.0

        for key in ("health", "energy", "happiness", "skill", "social", "other_welfare"):
            values[key] = clamp(float(values[key]))
        values["savings"] = max(0.0, float(values["savings"]))
        values["cash"] = max(-50.0, float(values["cash"]))
        values["t"] = state.t + 1
        if state.t < self.crisis_at:
            values["pre_crisis_peak_savings"] = max(
                state.pre_crisis_peak_savings, float(values["savings"])
            )
        return State(**values), invalid

