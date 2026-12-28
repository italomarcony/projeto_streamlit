# 05: Seções Comparação de Grupos e Conclusões Dinâmicas

**What to build:** Entregar a seção *Comparação de grupos* — com análise por curso preparatório, por gênero e por **Variável Categórica** escolhida dinamicamente (tabela de médias, contagem de estudantes por grupo, gráfico de barras agrupadas e leitura descritiva) — e a seção *Conclusões* com pelo menos três **Conclusões Dinâmicas** (melhor média, efeito do curso preparatório e maior correlação) recalculadas conforme a **Amostra Filtrada**, cada uma contendo resultado observado, interpretação, implicação prática e limitação.

**Blocked by:** 03: Seção Estatística Descritiva (Painel Estatístico), 04: Seção Visualização Gráfica (barras, histograma, boxplots, dispersão e correlação)

**Status:** ready-for-agent

- [x] **Comparação de Grupos** apresenta tabela de médias, contagem de estudantes, gráfico de barras agrupadas e leitura descritiva
- [x] Seletor de **Variável Categórica** permite alternar entre Gênero, Escolaridade dos responsáveis, Tipo de alimentação, Curso preparatório e Grupo étnico, mantendo destaque direto para Curso preparatório e Gênero
- [x] **Conclusões Dinâmicas** cobrem melhor desempenho médio, variação entre curso preparatório concluído vs não realizado e maior par de correlação
- [x] Cada conclusão inclui resultado observado, interpretação, implicação prática e limitação (explicitando que correlação/diferença observada não implica causalidade)
- [x] Conclusões se adaptam quando filtros deixam apenas um grupo ou amostra insuficiente para correlação
- [x] Testes automatizados validam comparações, textos dinâmicos e renderização das duas seções via `AppTest`
