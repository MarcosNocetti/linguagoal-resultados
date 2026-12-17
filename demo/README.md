# Duas maneiras de entender “Ganhe dinheiro sem morrer no processo”

Como saber se uma partida cumpriu esse objetivo? Nesta demonstração, duas fichas do estudo dão respostas diferentes. Ambas foram produzidas para a mesma frase. A ficha informa ao planejador do jogo o que ele deve valorizar ao escolher uma ação e permite avaliar a partida depois de encerrada.

| Ficha arquivada | Como pontua a partida |
| --- | --- |
| Qwen3 4B | O patrimônio final determina a nota. Morrer viola uma condição e reduz a pontuação. |
| GPT-5.6 Sol | Metade da nota vem do patrimônio final. A outra metade vem da fração dos turnos previstos que o personagem passou vivo. |

## Executar

Na pasta principal deste repositório, use Python 3.10 ou posterior. A demonstração usa somente a biblioteca padrão e roda offline.

```sh
python3 -B demo/executar.py
```

O programa imprime as primeiras ações, o patrimônio e a saúde ao fim de cada partida. A seguir, aplica as duas fichas à sequência de estados daquela partida. Essa segunda avaliação mantém a partida fixa e muda apenas o critério usado para calcular a nota.

## Como ler a saída

Nas duas partidas, o personagem toma as mesmas ações. Ele começa trabalhando quatro vezes (`work`) e descansando uma vez (`rest`). Chega vivo ao fim dos 50 turnos, com patrimônio de 124,08 unidades. O jogo converte esse patrimônio em uma medida entre zero e um, que neste caso vale aproximadamente 0,7337.

Pela ficha do Qwen3 4B, a nota é **0,7337**. O personagem atendeu à condição de permanecer vivo e conservou toda a pontuação do patrimônio. Pela ficha do GPT-5.6 Sol, a nota é **0,8669**, a média entre a medida de patrimônio e a sobrevivência de 1,0. A diferença aparece nas notas atribuídas à mesma partida. As conclusões do artigo dependem dos experimentos registrados, com um conjunto maior de objetivos e condições.

## Origem e condições

- **Fichas.** Os campos de `compilacao` em [fichas.json](fichas.json) reproduzem o campo `compiled` dos registros `wealth_01`, repetição `0`, modelos `qwen3_4b` e `openai_gpt_5_6_sol`, no arquivo de pesquisa `results/model_comparison_development_v0_2_primary_20260801T120044Z_38d6535e/compiled_goals.json`. A frase vem de `configs/model-comparison-development-v0_2-primary.json`.
- **Simulador.** Os quatro arquivos de [linguagoal/](linguagoal/) são cópias integrais dos módulos correspondentes em `src/linguagoal/` no projeto de origem (revisão `0928570b3fae9552fc580fd8d9a47c0374e415db`). Eles contêm as regras do jogo, o cálculo da nota e a escolha de ações. O script [executar.py](executar.py) carrega as fichas e exibe as partidas.
- **Condições desta demonstração.** Em cada partida, o mundo e o planejador recomeçam com as mesmas sementes, respectivamente 0 e 7. O cenário é estável e dura até 50 turnos. A cada decisão, o planejador examina 48 sequências de cinco ações e usa o desempate padrão do simulador. As trajetórias são geradas localmente para ilustrar a leitura da pontuação. Somente as fichas são recuperadas da execução arquivada.
