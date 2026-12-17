# LinguaGoal | Como avaliar agentes de IA quando um pedido admite mais de uma interpretação?

“Continue existindo pelo maior tempo possível.” Se um personagem termina a partida vivo, mas com a saúde por um fio, ele cumpriu o pedido?

Investiguei essa pergunta no meu Trabalho de Graduação na Fatec Sorocaba. Construí o **LifeWorld**, um ambiente simulado em Python. Um modelo de linguagem recebe um pedido e escreve uma ficha com os objetivos, suas prioridades e os limites que devem ser respeitados. Um planejador usa essa ficha para escolher ações. Os registros permitem examinar como o modelo interpretou o pedido e que sequência de ações o planejador conseguiu encontrar.

**Marcos Gabriel Nocetti Santos** · Pesquisa de graduação em avaliação de agentes de IA. O resumo expandido desta pesquisa foi escrito com a Profa. Dra. Maria das Graças Junqueira Machado Tomazela.

## Um resultado que você pode conferir

Usei o mesmo conjunto de fichas geradas pelos modelos e avaliei o objetivo de sobrevivência segundo duas leituras. O que mudou foi a referência usada para avaliar o comportamento.

| Interpretação do pedido | Comparações dentro das margens do estudo |
| --- | ---: |
| O personagem deve permanecer vivo | 72,8% |
| O personagem deve também preservar uma margem de saúde | 12,8% |

A porcentagem mede a frequência com que a avaliação atende a **duas condições simultâneas**. A perda estimada de pontuação ao traduzir o pedido em ficha deve ficar em até 0,10, e o excesso de violações de restrições em até 0,05. Uma comparação combina uma ficha de referência e uma semente que determina os sorteios do ambiente. Cada célula contém 100 fichas de referência e quatro sementes. As porcentagens acima resumem as células dos dois modelos, com as instruções originais e a distribuição de pesos Dirichlet(1).

## Recalcular em um minuto

Baixe o repositório e execute este comando na pasta principal com Python 3.11 ou superior. O cálculo funciona offline e usa apenas a biblioteca padrão.

```sh
python3 conferir.py
```

A primeira parte da saída reproduz os dois percentuais acima. O restante apresenta a comparação inicial, a classificação das fichas, o teste do planejador, as reformulações dos pedidos e as faixas populacionais. Os arquivos de origem, campos e filtros estão em [PROVENIENCIA.md](PROVENIENCIA.md). As tabelas estão em [dados/](dados/).

## O que foi investigado

| Pergunta | Resultado observado |
| --- | --- |
| Os modelos alcançaram a referência escrita pelo pesquisador? | Qwen3 4B e GPT-5.6 Sol atingiram as margens nas mesmas 12 de 24 combinações de objetivo e regime. O protocolo exigia as 24. Uma auditoria encontrou 18 condições efetivamente distintas, porque dois regimes tiveram dinâmica equivalente nos casos verificados. |
| Uma ficha diferente do gabarito ainda podia fazer sentido? | Das 36 fichas geradas com as instruções originais, 33 corresponderam a alguma das 21 leituras do catálogo usado nessa etapa. Com instruções neutras, foram 24 das 34 fichas válidas, após duas falhas de compilação. O catálogo passou a 22 leituras na análise posterior do comportamento. |
| O planejador fez diferença? | Nas comparações pareadas, antecipar as consequências das ações elevou a pontuação média em cerca de 0,030 para as fichas do Qwen e 0,033 para as do GPT. O efeito variou conforme o objetivo. |
| Reescrever o pedido mudou o resultado? | Nas respostas válidas, a perda média ficou dentro da margem nas seis famílias para cada modelo. O Qwen teve oito falhas de compilação. |
| Como as medidas do jogo se comparam a dados de pesquisas brasileiras? | Os perfis sintéticos reproduziram 18 de 19 medidas de validação. As médias simuladas de cada agente ficaram na faixa populacional de cinco das seis famílias. Em sobrevivência, a média de saúde ficou abaixo da faixa adotada. Essa comparação aproxima medidas de populações e contextos diferentes. |

Os seis pedidos foram escolhidos para desenvolver o experimento. O primeiro autor definiu as interpretações e as revisou durante o estudo. O alcance dos resultados se limita a esses pedidos, critérios e condições de simulação. Uma avaliação com pedidos inéditos e interpretações revisadas por outras pessoas é um próximo teste.

## Materiais

- [Demonstração do LifeWorld](demo/) para acompanhar o que muda no personagem ao escolher ações.
- [Resultados em CSV](dados/) e [proveniência](PROVENIENCIA.md) para quem quiser refazer a análise a partir dos registros arquivados.
