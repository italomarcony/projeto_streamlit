# Estudo Dirigido — Relatório Inicial, Respostas das Questões e Roteiro de Apresentação

Este documento reúne o material complementar do estudo dirigido **Desenvolvimento de um Sistema Web para Análise Estatística com Python e Streamlit**, com todos os valores calculados diretamente sobre a **Base Bruta** (`StudentsPerformance.csv`).

---

## Parte I — Preparação do Projeto

### Relatório da Atividade 1.1 — Investigação inicial da base

1. **Quantidade de registros e colunas:** **1.000 registros** (estudantes) e **8 colunas**.
2. **Classificação das variáveis:**
   - **Qualitativas (5):** `gender`, `race/ethnicity`, `parental level of education`, `lunch`, `test preparation course`.
   - **Quantitativas discretas (3):** `math score`, `reading score`, `writing score` (inteiros de 0 a 100).
3. **Nominais vs. Ordinais:**
   - **Nominais (sem ordem natural):** `gender`, `race/ethnicity`, `lunch`, `test preparation course`.
   - **Ordinal (possui ordem natural de escolaridade):** `parental level of education` (`some high school` < `high school` < `some college` < `associate's degree` < `bachelor's degree` < `master's degree`).
4. **Valores ausentes:** **0** em todas as 8 colunas.
5. **Registros duplicados:** **0** linhas duplicadas.
6. **Valores possíveis das variáveis categóricas:**
   - `gender`: `female` (518), `male` (482)
   - `race/ethnicity`: `group C` (319), `group D` (262), `group B` (190), `group E` (140), `group A` (89)
   - `parental level of education`: `some college` (226), `associate's degree` (222), `high school` (196), `some high school` (179), `bachelor's degree` (118), `master's degree` (59)
   - `lunch`: `standard` (645), `free/reduced` (355)
   - `test preparation course`: `none` (642), `completed` (358)

#### Questões de reflexão — Etapa 1
- **a) Por que é importante conhecer a estrutura da base antes de desenvolver uma aplicação?**  
  Para escolher corretamente os filtros, métricas e gráficos adequados a cada tipo de coluna, detectar cedo valores ausentes, duplicados ou tipos inesperados e evitar erros de cálculo ou interpretações inválidas na interface.
- **b) Qual é a diferença entre uma variável quantitativa e uma variável qualitativa?**  
  Variáveis **quantitativas** expressam quantidades numéricas que admitem operações aritméticas (como notas de 0 a 100). Variáveis **qualitativas** (categóricas) classificam observações em categorias ou atributos (como gênero ou tipo de alimentação).
- **c) Por que uma variável categórica não deve ser analisada da mesma maneira que uma variável quantitativa?**  
  Porque categorias não possuem magnitude numérica (calcular média ou desvio padrão de gênero ou grupo étnico não tem sentido estatístico); variáveis categóricas devem ser analisadas por frequências, proporções e agrupamentos.

---

### Questões de reflexão — Etapa 2 (Preparando o ambiente)
- **a) Qual é a finalidade do Streamlit?**  
  Permitir construir rapidamente aplicações web interativas de ciência de dados diretamente em Python, sem necessidade de escrever HTML, CSS ou JavaScript manualmente.
- **b) Qual é a função do arquivo `app.py`?**  
  É o ponto de entrada principal da aplicação: concentra a leitura da base, a lógica de filtragem, os cálculos estatísticos, a geração dos gráficos e a definição da interface web.
- **c) O que acontece quando o código é alterado e a aplicação é atualizada?**  
  O Streamlit reexecuta o script `app.py` de cima para baixo preservando o estado dos widgets (`st.session_state`), refletindo imediatamente as alterações na interface do navegador.

---

## Parte II — Leitura e Exploração dos Dados

### Questões de reflexão — Etapa 3
- **a) Qual é a diferença entre `st.dataframe()` e `st.table()`?**  
  `st.dataframe()` exibe uma tabela interativa (com rolagem, ordenação por coluna, busca e redimensionamento), ideal para bases maiores; `st.table()` renderiza uma tabela estática completa na página, mais indicada para resumos pequenos.
- **b) Como o `slider` modifica a apresentação dos dados?**  
  Ele retorna um inteiro escolhido pelo usuário que é passado diretamente para `df_filtrado.head(quantidade)`, reexecutando o script e exibindo exatamente o número selecionado de linhas.
- **c) Por que a apresentação de informações sobre valores ausentes é importante?**  
  Valores ausentes reduzem o tamanho efetivo da amostra, podem introduzir viés nas médias e correlações e exigem tratamento explícito antes de análises estatísticas.

---

## Parte III — Componentes Interativos e Filtragem

### Questões de reflexão — Etapa 4
- **a) Qual é a diferença entre `selectbox` e `multiselect`?**  
  `selectbox` permite escolher exatamente **uma** opção por vez; `multiselect` permite selecionar **zero, uma ou várias** opções simultaneamente (retornando uma lista).
- **b) Como combinar condições de filtragem no Pandas?**  
  Usando máscaras booleanas combinadas com o operador `&` (E lógico), por exemplo combinando `df[col].isin(valores)` para cada filtro ativo sobre o mesmo índice.
- **c) Por que todos os indicadores e gráficos deverão utilizar o DataFrame filtrado?**  
  Para garantir consistência analítica: quando o usuário seleciona um subgrupo na barra lateral, todo o **Painel Estatístico**, gráficos, **Comparação de Grupos** e **Conclusões Dinâmicas** devem refletir exatamente aquela **Amostra Filtrada**, sem misturar valores da **Base Bruta** com subconjuntos parciais.

---

## Parte IV — Estatística Descritiva

### Questões de reflexão — Etapa 5
- **a) Qual é a diferença entre média e mediana?**  
  A **média** é a soma dos valores dividida pela quantidade de observações e é sensível a valores extremos (*outliers*). A **mediana** é o valor central da distribuição ordenada (50% abaixo, 50% acima) e é resistente a valores extremos.
- **b) Como a amplitude e o desvio padrão ajudam a compreender a dispersão?**  
  A **amplitude** (`máximo − mínimo`) mostra a extensão total dos dados, mas depende apenas dos dois extremos. O **desvio padrão amostral** mede o afastamento médio das notas em torno da média, oferecendo uma visão muito mais fiel de quão espalhadas estão as notas.
- **c) Qual é a relação entre o segundo quartil e a mediana?**  
  O segundo quartil (**Q2**, percentil 50%) é matematicamente idêntico à **mediana**: na base completa, ambos são `66.00` em Matemática, `70.00` em Leitura e `69.00` em Escrita.
- **d) Como apresentar a moda quando existem dois ou mais valores igualmente frequentes?**  
  Identificando todos os valores que atingem a frequência máxima e exibindo-os em conjunto (ex.: `"20, 40"` em distribuições bimodais/multimodais), em vez de mostrar apenas o primeiro e esconder os demais. Quando todos os valores têm frequência 1 (em amostra com mais de 1 registro), indica-se `"Sem moda"`.
- **e) O que acontece com os indicadores quando os filtros são modificados?**  
  O script é reexecutado com a nova **Amostra Filtrada** e todos os cartões (`st.metric`) e a tabela comparativa do **Painel Estatístico** são recalculados automaticamente.

---

## Parte V — Visualização de Dados

### Questões — Etapa 6 (Gráfico de barras — base completa)
- **a) Qual disciplina apresenta maior média?** **Leitura** (`69.17`).
- **b) Qual apresenta menor média?** **Matemática** (`66.09`).
- **c) As diferenças observadas são expressivas em termos descritivos?**  
  São diferenças moderadas (~3,08 pontos entre Leitura e Matemática, e ~1,12 ponto entre Leitura e Escrita `68.05`), relativamente pequenas diante do desvio padrão de ~15 pontos em cada disciplina.
- **d) Os resultados se modificam quando os filtros são aplicados?**  
  Sim. Por exemplo, filtrando apenas `male`, **Matemática** (`68.73`) passa a ter média maior que Leitura (`65.47`) e Escrita (`63.31`).

### Questões — Etapa 7 (Histograma e Boxplot — base completa)
- **Histograma:**
  - **a) A distribuição parece aproximadamente simétrica?** Aproximadamente em formato de sino, mas com leve cauda à esquerda.
  - **b) Existem concentrações de notas em determinados intervalos?** Sim, há forte concentração entre **55 e 80 pontos** nas três disciplinas.
  - **c) Há indícios de assimetria?** Sim, leve **assimetria negativa (à esquerda)**, refletida pelas notas muito baixas na cauda esquerda e pela mediana ligeiramente acima da média em Leitura (`70` vs `69.17`) e Escrita (`69` vs `68.05`).
  - **d) Como a quantidade de intervalos modifica a aparência do histograma?** Poucos intervalos suavizam demais e escondem detalhes locais; muitos intervalos criam ruído visual com barras irregulares. O *slider* ajuda a escolher um equilíbrio claro.
- **Boxplot:**
  - **a) Posição aproximada da mediana:** Matemática `66`, Leitura `70`, Escrita `69`.
  - **b) Amplitude interquartílica (`IQR = Q3 − Q1`):** Matemática `20.0` (`77 − 57`), Leitura `20.0` (`79 − 59`), Escrita `21.25` (`79 − 57.75`).
  - **c) Existem possíveis valores discrepantes (*outliers*)?** Sim, todos na extremidade inferior (regra `Q1 − 1,5 × IQR`): 8 em Matemática (de `0` a `26`), 6 em Leitura (de `17` a `28`) e 5 em Escrita (de `10` a `23`).
  - **d) Principal diferença entre histograma e boxplot:** O histograma mostra o formato detalhado e a frequência por faixa de valores; o boxplot resume rapidamente mediana, quartis (IQR) e valores discrepantes, facilitando comparar múltiplas distribuições lado a lado.

### Questões — Etapa 8 (Dispersão e Correlação — base completa)
- **Dispersão:**
  - **a) Tendência crescente ou decrescente?** Nitidamente **crescente** em todos os pares de disciplinas.
  - **b) A relação parece aproximadamente linear?** Sim, os pontos se concentram ao longo de uma faixa diagonal ascendente (especialmente estreita entre Leitura e Escrita).
  - **c) Existem observações afastadas do padrão geral?** Sim, há alguns estudantes com notas baixas extremas ou combinação mais dispersa entre Matemática e as disciplinas verbais.
  - **d) O gráfico permite afirmar que uma disciplina causa melhor desempenho na outra?** **Não.** Ele mostra apenas associação entre variáveis, não relação de causa e efeito.
- **Correlação de Pearson:**
  - **a) Qual par apresenta maior correlação?** **Leitura e Escrita** (`r = 0.9546`), seguidas por Matemática e Leitura (`r = 0.8176`) e Matemática e Escrita (`r = 0.8026`).
  - **b) Existem correlações negativas?** Não; todas são positivas e fortes (`r > 0.80`).
  - **c) Como interpretar um coeficiente próximo de zero?** Indica ausência de associação **linear** entre as duas variáveis (embora ainda possa existir relação não linear).
  - **d) Uma correlação elevada indica causalidade?** **Não.** Pode haver variáveis terceiras (hábito de estudo, contexto escolar, vocabulário) influenciando ambas as notas simultaneamente.

---

## Parte VI — Comparação entre Grupos

### Questões — Etapa 9.1 (Curso preparatório — base completa)
- **a) Qual grupo apresenta maior média em matemática?** Quem concluiu o curso (`completed`: `69.70`, n=358) vs. quem não concluiu (`none`: `64.08`, n=642) — diferença de `+5.62` pontos.
- **b) A diferença ocorre também em leitura e escrita?** Sim: em Leitura (`73.89` vs `66.53`, `+7.36`) e ainda maior em Escrita (`74.42` vs `64.50`, `+9.92`).
- **c) Os resultados são semelhantes nas três disciplinas?** Sim na direção (vantagem consistente para `completed`), sendo mais expressiva em Escrita e Leitura do que em Matemática.
- **d) É possível afirmar que o curso preparatório causou a diferença observada? Justifique.**  
  **Não.** Trata-se de dados observacionais, não de um experimento controlado aleatorizado. Estudantes que escolhem fazer o curso podem já possuir maior motivação, apoio familiar ou preparo prévio (viés de autosseleção).

### Questões — Etapa 9.2 e Desafio adicional (Comparação entre grupos)
- **Comparação por gênero (base completa):**
  - `female` (n=518): Matemática `63.63`, Leitura `72.61`, Escrita `72.47`.
  - `male` (n=482): Matemática `68.73`, Leitura `65.47`, Escrita `63.31`.
  - **Leitura descritiva:** na base completa, estudantes do gênero feminino apresentam médias maiores em Leitura (`+7.14`) e Escrita (`+9.16`), enquanto estudantes do gênero masculino apresentam média maior em Matemática (`+5.10`).
- **a) Por que é importante apresentar a quantidade de observações de cada grupo?**  
  Porque médias calculadas em grupos muito pequenos são muito mais instáveis e sensíveis a valores extremos do que médias de grupos grandes.
- **b) Uma diferença entre médias garante que exista uma diferença estatisticamente significativa?**  
  **Não.** Diferenças descritivas podem ocorrer por variação amostral aleatória; para avaliar significância estatística seria necessário aplicar testes de hipótese apropriados e intervalos de confiança.
- **c) Como os filtros podem modificar os resultados das comparações?**  
  Ao restringir a amostra (por exemplo, analisando apenas um tipo de alimentação ou escolaridade), tanto as médias quanto os tamanhos de cada grupo mudam — podendo reduzir, ampliar ou até inverter diferenças observadas na base completa (fenômeno ligado ao paradoxo de Simpson).

---

## Parte VII — Organização do Sistema

### Questões — Etapa 10
- **a) Qual é a vantagem de organizar o código em funções?**  
  Elimina repetição de código, facilita manutenção, melhora a legibilidade e permite testar cada responsabilidade (carregamento, filtragem, estatística, gráficos e conclusões) isoladamente.
- **b) Como a divisão em seções facilita a navegação?**  
  Evita uma página única extensa e cansativa, permitindo que o usuário vá direto à etapa analítica desejada mantendo os filtros sempre acessíveis na barra lateral.
- **c) Por que a interface deve apresentar mensagens quando não existem dados para determinada análise?**  
  Para evitar falhas técnicas (`ZeroDivisionError`, gráficos vazios ou `NaN` inesperados) e orientar o usuário sobre como recuperar a visualização (por exemplo, clicando em *Resetar filtros*).

---

## Parte VIII — Interpretação e Validação

### Questões — Etapa 11 (Conclusões)
- **a) Qual é a diferença entre descrever um resultado e interpretá-lo?**  
  **Descrever** é relatar o número observado (ex.: *"Leitura teve média 69,17 e Matemática 66,09"*). **Interpretar** é atribuir sentido no contexto do problema, considerar limitações e apontar implicações práticas sem extrapolar os dados.
- **b) Por que uma correlação não demonstra causalidade?**  
  Porque duas variáveis podem variar juntas por influência de fatores externos (variáveis de confusão), causalidade reversa ou coincidência amostral.
- **c) Quais limitações devem ser consideradas antes de generalizar os resultados?**  
  Natureza sintética/observacional da base, ausência de variáveis contextuais importantes (frequência, escola, método de ensino), sensibilidade a **Amostras Filtradas** pequenas e ausência de testes inferenciais.

### Checklist de validação — Etapa 12
- [x] O sistema inicia corretamente com `streamlit run app.py`.
- [x] O arquivo CSV é carregado e validado.
- [x] Quantidade de registros, variáveis, tipos, valores ausentes e duplicados são exibidos.
- [x] Os cinco **Filtros Categóricos** funcionam isoladamente e combinados.
- [x] **Painel Estatístico**, gráficos, **Comparação de Grupos** e **Conclusões Dinâmicas** utilizam exclusivamente a **Amostra Filtrada**.
- [x] Histograma ajusta intervalos, dispersão escolhe duas disciplinas e mapa de correlação usa `imshow()`.
- [x] Amostra vazia e amostra com 1 registro são tratadas sem erros.
- [x] Navegação em 6 seções clara e organizada.

### Registro da Atividade 12.1 — Teste de utilização *(preencha após testar com um colega/familiar)*
1. **Melhoria 1 registrada:** `[Ex.: Adicionamos o botão "Resetar filtros" no topo da barra lateral e o contador "Amostra Filtrada: X de 1000 estudantes" para deixar claro quantos registros restam após filtrar.]`
2. **Melhoria 2 registrada:** `[Ex.: Traduzimos todos os rótulos de variáveis e eixos para português e adicionamos abas separadas em Comparação de grupos para facilitar localizar Curso preparatório, Gênero e outras variáveis.]`

---

## Parte IX — Documentação e Apresentação

### Questão — Etapa 13
- **Por que a documentação é importante para que outras pessoas consigam executar e manter uma aplicação?**  
  Porque registra pré-requisitos, versões de bibliotecas (`requirements.txt`), comando de execução, estrutura dos dados e propósito do sistema, garantindo reprodutibilidade e reduzindo o tempo necessário para que outra pessoa (ou o próprio autor no futuro) entenda e evolua o código.

### Roteiro da Apresentação Prática (Etapa 14 — 10 a 15 minutos)

| Tempo | Tópico | O que demonstrar e explicar |
|---|---|---|
| **0–2 min** | 1. Objetivo e 2. Base de dados | Mostrar a *Página inicial* e *Exploração dos dados*: 1.000 estudantes, 8 colunas (5 qualitativas, 3 quantitativas), 0 nulos e 0 duplicados. |
| **2–4 min** | 3. Organização do código | Explicar rapidamente a modularização em `app.py` (`carregar_dados`, `aplicar_filtros`, `calcular_estatisticas`, `construir_graficos`, `calcular_comparacao_grupos`, `construir_conclusoes`) e a suíte de testes em `tests/test_app.py`. |
| **4–6 min** | 4. Demonstração dos filtros | Aplicar 1 filtro, depois 2+ filtros combinados, mostrar o contador da **Amostra Filtrada**, testar amostra vazia (aviso defensivo) e usar *Resetar filtros*. |
| **6–8 min** | 5. Painel Estatístico | Navegar para *Estatística descritiva*: trocar a **Disciplina** no `selectbox`, explicar diferença média vs mediana, desvio padrão amostral (`ddof=1`), Q2 = mediana e tratamento de moda multimodal. |
| **8–10 min** | 6. Visualização gráfica | Percorrer barras de médias, ajustar o *slider* de bins no histograma, comparar os 3 boxplots (destacando outliers inferiores), testar 2 disciplinas na dispersão e explicar o mapa de correlação (`r = 0.95` entre Leitura e Escrita). |
| **10–12 min** | 7. Comparação de grupos e 8. Conclusões | Mostrar as abas *Curso preparatório*, *Gênero* e o seletor dinâmico; depois abrir *Conclusões* e aplicar um filtro para provar que as conclusões se recalculam dinamicamente, enfatizando **correlação ≠ causalidade**. |
| **12–14 min** | 9. Dificuldades e soluções | Destacar cuidados técnicos: `plt.close(fig)` para não vazar memória, tratamento de amostra com 0 ou 1 registro (`N/A` na variância/correlação e proteção no `slider`), e `on_click` no botão *Resetar filtros* com `st.session_state`. |
