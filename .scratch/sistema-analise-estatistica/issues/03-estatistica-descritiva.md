# 03: Seção Estatística Descritiva (Painel Estatístico)

**What to build:** Disponibilizar na seção *Estatística descritiva* o cálculo reutilizável do **Painel Estatístico** completo (média, mediana, moda multimodal, mínimo, máximo, amplitude, variância amostral, desvio padrão amostral, Q1, Q2 e Q3) sobre a **Amostra Filtrada**, com seletor de **Disciplina**, cartões de destaque em colunas e tabela comparativa lado a lado das três **Disciplinas**, tratando graciosamente amostras com 0 ou 1 registro.

**Blocked by:** 01: Base de dados, ambiente, navegação lateral e filtros integrados

**Status:** ready-for-agent

- [x] Função reutilizável calcula todas as 11 medidas descritivas a partir de uma série numérica
- [x] Moda apresenta todos os valores empatados em distribuições multimodais e trata ausência de repetição
- [x] Variância e desvio padrão utilizam definição amostral e exibem `N/A` quando há menos de 2 registros
- [x] Seletor de **Disciplina** atualiza cartões de destaque (média, mediana, desvio padrão, mínimo e máximo)
- [x] Tabela comparativa apresenta todas as 11 medidas para as três **Disciplinas** simultaneamente
- [x] Testes automatizados validam cálculos exatos, moda multimodal e amostras de tamanho 0 e 1
