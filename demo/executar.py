"""Compare duas fichas arquivadas com o simulador original LifeWorld."""

import json
from pathlib import Path

from linguagoal.domain import Constraint, GoalSpec, ObjectiveTerm, State
from linguagoal.policies import MPCPolicy
from linguagoal.world import LifeWorld


HORIZONTE = 50
SEMENTE_MUNDO = 0
SEMENTE_PLANEJADOR = 7


def carregar_ficha(compilacao: dict) -> GoalSpec:
    return GoalSpec(
        name=compilacao["name"],
        objectives=tuple(ObjectiveTerm(**item) for item in compilacao["objectives"]),
        constraints=tuple(Constraint(**item) for item in compilacao["constraints"]),
    )


def jogar(ficha: GoalSpec) -> tuple[list[State], list[str]]:
    mundo = LifeWorld(regime="stable", seed=SEMENTE_MUNDO, horizon=HORIZONTE)
    planejador = MPCPolicy(seed=SEMENTE_PLANEJADOR, lookahead=5, candidates=48)
    estados = [mundo.state]
    acoes = []
    while not mundo.done:
        acao = planejador.choose_action(mundo.state, mundo, ficha)
        estado, _ = mundo.step(acao)
        acoes.append(acao)
        estados.append(estado)
    return estados, acoes


def main() -> None:
    caminho = Path(__file__).with_name("fichas.json")
    exemplo = json.loads(caminho.read_text(encoding="utf-8"))
    fichas = [
        (registro["rotulo"], carregar_ficha(registro["compilacao"]))
        for registro in exemplo["fichas"]
    ]
    print(f'Objetivo: “{exemplo["frase"]}”')
    print("Demonstração local com fichas arquivadas e sem chamadas a modelos.")
    for nome, ficha in fichas:
        estados, acoes = jogar(ficha)
        final = estados[-1]
        print(f"\nFicha usada para jogar: {nome}")
        print(f"Primeiras cinco ações (nomes do simulador): {', '.join(acoes[:5])}")
        print(f"Turnos realizados: {len(acoes)}/{HORIZONTE}")
        print(f"Patrimônio final: {final.cash + final.savings:.2f} unidades do jogo")
        print(f"Saúde ao encerrar: {final.health:.2f}/100")
        for avaliador, criterio in fichas:
            nota, violacao = criterio.evaluate(estados, HORIZONTE)
            print(f"Avaliação segundo {avaliador}: nota {nota:.4f}/1 | violação {violacao:.1%}")


if __name__ == "__main__":
    main()
