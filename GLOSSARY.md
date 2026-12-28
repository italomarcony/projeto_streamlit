# Análise Estatística de Desempenho Estudantil

Vocabulário compartilhado do sistema web em Streamlit para exploração, filtragem, estatística descritiva, visualização e interpretação do desempenho de estudantes em avaliações.

## Language

**Base Bruta**:
O conjunto completo de registros carregado de `StudentsPerformance.csv` sem nenhum filtro aplicado.
_Avoid_: Dados originais, tabela mãe, raw data

**Amostra Filtrada**:
O subconjunto da **Base Bruta** que satisfaz simultaneamente todos os **Filtros Categóricos** ativos na barra lateral; toda métrica, gráfico, comparação e **Conclusão Dinâmica** deriva exclusivamente dela.
_Avoid_: Dados filtrados, subset, recorte

**Disciplina**:
Uma das três variáveis quantitativas de desempenho avaliadas: Matemática (`math score`), Leitura (`reading score`) ou Escrita (`writing score`).
_Avoid_: Matéria, prova, nota, score

**Variável Categórica**:
Um dos cinco atributos qualitativos de perfil do estudante na **Base Bruta**: Gênero (`gender`), Grupo étnico (`race/ethnicity`), Escolaridade dos responsáveis (`parental level of education`), Tipo de alimentação (`lunch`) e Curso preparatório (`test preparation course`).
_Avoid_: Dimensão, coluna de texto, atributo

**Filtro Categórico**:
Um controle `multiselect` na barra lateral associado a uma **Variável Categórica** que restringe a **Amostra Filtrada** às categorias selecionadas.
_Avoid_: Seletor lateral, critério

**Painel Estatístico**:
O conjunto das onze medidas descritivas (média, mediana, moda, mínimo, máximo, amplitude, variância amostral, desvio padrão amostral, Q1, Q2 e Q3) calculadas sobre uma **Disciplina** na **Amostra Filtrada**.
_Avoid_: Resumo estatístico, métricas, indicadores

**Comparação de Grupos**:
O agrupamento da **Amostra Filtrada** por uma **Variável Categórica** exibindo médias por **Disciplina**, quantidade de estudantes por grupo, gráfico de barras agrupadas e leitura descritiva.
_Avoid_: Quebra por grupo, segmentação

**Conclusão Dinâmica**:
Um bloco interpretativo recalculado automaticamente a partir da **Amostra Filtrada**, contendo resultado estatístico observado, interpretação, implicação prática e limitação.
_Avoid_: Insight, resumo final, texto de conclusão
