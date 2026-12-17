from __future__ import annotations

import random
from dataclasses import dataclass

from .domain import GoalSpec, State
from .world import ACTIONS, LifeWorld


class Policy:
    name = "base"

    def choose_action(self, state: State, world: LifeWorld, goal: GoalSpec) -> str:
        raise NotImplementedError


class RandomPolicy(Policy):
    name = "random"

    def __init__(self, seed: int) -> None:
        self._rng = random.Random(seed)

    def choose_action(self, state: State, world: LifeWorld, goal: GoalSpec) -> str:
        return self._rng.choice(ACTIONS)


class GreedyPolicy(Policy):
    name = "greedy"

    def choose_action(self, state: State, world: LifeWorld, goal: GoalSpec) -> str:
        ranked: list[tuple[float, str]] = []
        for action in ACTIONS:
            predicted = world.public_transition(state, action)
            score, _ = goal.evaluate([state, predicted], horizon=1)
            ranked.append((score, action))
        ranked.sort(key=lambda item: (-item[0], item[1]))
        return ranked[0][1]


# Criterios de desempate suportados pelo MPCPolicy. "lexicographic" e o
# padrao publicado: em empate, vence a menor string de ACTIONS ("eat"). Isso
# nao e intencional — e um artefato da ordem alfabetica — mas trocar o
# padrao reescreveria todo numero ja publicado em results/. "random" e a
# alternativa declarada para analise de sensibilidade (ver tie_break_sensitivity.py).
TIE_BREAK_CRITERIA = ("lexicographic", "random")


@dataclass
class MPCPolicy(Policy):
    seed: int
    lookahead: int = 5
    candidates: int = 48
    tie_break: str = "lexicographic"
    name: str = "mpc"

    def __post_init__(self) -> None:
        self._rng = random.Random(self.seed)

    def choose_action(self, state: State, world: LifeWorld, goal: GoalSpec) -> str:
        if self.tie_break not in TIE_BREAK_CRITERIA:
            raise ValueError(f"tie_break desconhecido: {self.tie_break!r}")

        sequences: list[tuple[str, ...]] = []
        for action in ACTIONS:
            sequences.append((action,) * self.lookahead)
        for _ in range(max(0, self.candidates - len(sequences))):
            sequences.append(tuple(self._rng.choice(ACTIONS) for _ in range(self.lookahead)))

        # Uma unica passada, sem depender do tie_break: calcula o score de
        # cada candidata e a acao inicial que ela propoe. O tie_break so
        # decide COMO escolher entre elas, depois desta lista pronta —
        # garante que os dois criterios enxergam exatamente os mesmos scores.
        # Nao ha penalidade externa de violacao: goal.evaluate ja desconta
        # 0,50 x violacao (F5; o termo -0,02 x violacao era um double-count
        # sem efeito em decisao — ablacoes D/E e test_penalty_removal.py).
        scored: list[tuple[float, str]] = []
        for sequence in sequences:
            simulated = state
            trajectory = [state]
            for action in sequence:
                if not simulated.alive or simulated.t >= world.horizon:
                    break
                simulated = world.public_transition(simulated, action)
                trajectory.append(simulated)
            score, _ = goal.evaluate(trajectory, horizon=len(sequence))
            scored.append((score, sequence[0]))

        if self.tie_break == "lexicographic":
            # Comportamento original, preservado bit a bit: percorre na
            # ordem das candidatas e so troca o melhor em vitoria estrita ou
            # empate com string menor.
            best_score = float("-inf")
            best_action = ACTIONS[0]
            for candidate_score, candidate_action in scored:
                if candidate_score > best_score or (
                    candidate_score == best_score and candidate_action < best_action
                ):
                    best_score = candidate_score
                    best_action = candidate_action
            return best_action

        # tie_break == "random": coleta todas as acoes iniciais empatadas no
        # melhor score, ordena para tornar a lista deterministica e sorteia
        # com o rng da politica.
        best_score = max(candidate_score for candidate_score, _ in scored)
        tied_actions = sorted(
            {
                candidate_action
                for candidate_score, candidate_action in scored
                if candidate_score == best_score
            }
        )
        return self._rng.choice(tied_actions)


def make_policy(name: str, seed: int, planner: dict[str, object]) -> Policy:
    if name == "random":
        return RandomPolicy(seed)
    if name == "greedy":
        return GreedyPolicy()
    if name == "mpc":
        return MPCPolicy(
            seed=seed,
            lookahead=int(planner.get("lookahead", 5)),
            candidates=int(planner.get("candidates", 48)),
            tie_break=str(planner.get("tie_break", "lexicographic")),
        )
    raise ValueError(f"unknown policy: {name}")

