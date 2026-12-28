# 04: Seção Visualização Gráfica (barras, histograma, boxplots, dispersão e correlação)

**What to build:** Entregar na seção *Visualização gráfica* os gráficos Matplotlib construídos exclusivamente sobre a **Amostra Filtrada**: barras comparando as médias das três **Disciplinas**, histograma da **Disciplina** selecionada com *slider* de intervalos, boxplot individual e boxplots comparativos das três **Disciplinas**, gráfico de dispersão com dois seletores de **Disciplina**, matriz de correlação de Pearson em tabela e mapa de correlação colorido com `imshow()`.

**Blocked by:** 01: Base de dados, ambiente, navegação lateral e filtros integrados

**Status:** ready-for-agent

- [ ] Gráfico de barras exibe as médias das três **Disciplinas** sobre a **Amostra Filtrada**
- [ ] Histograma responde ao seletor de **Disciplina** e ao controle deslizante de quantidade de intervalos
- [ ] Boxplot individual da **Disciplina** selecionada e gráfico comparativo com os boxplots das três **Disciplinas** são exibidos
- [ ] Gráfico de dispersão permite escolher duas **Disciplinas** independentemente
- [ ] Matriz de correlação de Pearson exibida em tabela e mapa de correlação com `imshow()` contendo nomes das **Disciplinas**, barra de cores, coeficientes anotados e título explicativo
- [ ] Figuras Matplotlib são encerradas após renderização e amostras insuficientes para correlação são tratadas sem erro
- [ ] Testes automatizados validam geração de todas as figuras e renderização da seção via `AppTest`
