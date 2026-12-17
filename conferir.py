"""Recalcula os números da divulgação a partir dos CSV arquivados. Uso: python3 conferir.py"""
import csv
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

DADOS = Path(__file__).resolve().parent / "dados"
CEM = Decimal(100)


def linhas(arquivo):
    with (DADOS / arquivo).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def por_modelo(registros):
    grupos = defaultdict(list)
    for r in registros:
        grupos[r["model_id"]].append(r)
    return dict(sorted(grupos.items()))


def media(registros, coluna):
    return sum(Decimal(r[coluna]) for r in registros) / len(registros)


def porcentagem(valor):
    return str((CEM * valor).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)).replace(".", ",") + "%"


def contagem(registros, coluna):
    return f"{sum(int(r[coluna]) for r in registros)}/{len(registros)}"


def main():
    resultados = linhas("pi_orientada_a1.csv")
    sobrevivencia = [r for r in resultados if r["scope"] == "primary" and r["family"] == "survival"]
    print("Pedido de sobrevivência • instruções originais, pesos α=1")
    for leitura, descricao in [("binario", "Permanecer vivo"), ("qualidade", "Preservar também uma margem de saúde")]:
        grupo = [r for r in sobrevivencia if r["reading"] == leitura]
        # As linhas têm o mesmo tamanho. A média dá peso igual a cada condição.
        tamanhos = {int(r["n_samples"]) for r in grupo}
        if tamanhos != {400}:
            raise ValueError(f"Tamanhos de célula inesperados para {leitura}: {tamanhos}")
        print(f"  {descricao}: {porcentagem(media(grupo, 'pi_c'))} • {len(grupo)} células")

    print("\nComparação inicial com a referência do pesquisador")
    for modelo, grupo in por_modelo(linhas("h1.csv")).items():
        print(f"  {modelo}: {contagem(grupo, 'pass')} combinações previstas dentro das margens")

    print("\nFichas compatíveis com pelo menos uma interpretação do catálogo histórico")
    for protocolo in ["orientada", "neutra"]:
        fichas = [r for r in linhas(f"classificacao_{protocolo}.csv") if r["scope"] == "primary"]
        print(f"  Instrução {protocolo}: {contagem(fichas, 'admissible')} fichas válidas")
    print(f"  Leituras nos dois catálogos: {len(linhas('catalogo_21.csv'))} e {len(linhas('catalogo_22.csv'))}")

    print("\nPlanejamento • vantagem média sobre a escolha pelo ganho imediato")
    for r in linhas("h2.csv"):
        if r["recorte"] == "geral":
            print(f"  {r['modelo']}: {r['delta_medio']} em {r['n']} pares")
    print("\nReformulação dos pedidos • famílias dentro da margem, entre compilações válidas")
    for modelo, grupo in por_modelo(linhas("h3.csv")).items():
        dentro = sum(r["passa_margem"] == "True" for r in grupo)
        print(f"  {modelo}: {dentro}/{len(grupo)}")
    print("\nReferências populacionais brasileiras")
    print(f"  {contagem(linhas('h4_validacao.csv'), 'pass')} medidas validadas nos perfis sintéticos")
    for modelo, grupo in por_modelo(linhas("h4_faixas.csv")).items():
        print(f"  {modelo}: {contagem(grupo, 'inside_human_95_range')} famílias dentro da faixa populacional")


if __name__ == "__main__":
    main()
