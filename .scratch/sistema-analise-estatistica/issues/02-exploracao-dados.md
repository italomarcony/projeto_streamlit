# 02: Seção Exploração dos Dados e qualidade da base

**What to build:** Permitir que o usuário inspecione a **Amostra Filtrada** e a qualidade dos dados na seção *Exploração dos dados*: indicadores em colunas (total de registros, colunas e duplicados), tabela diagnóstica com nomes das variáveis, tipos de dados e valores ausentes, *slider* para escolher quantas linhas exibir e *checkbox* para mostrar ou ocultar a tabela completa.

**Blocked by:** 01: Base de dados, ambiente, navegação lateral e filtros integrados

**Status:** ready-for-agent

- [ ] Métricas de registros, colunas e registros duplicados exibidas em colunas sobre a **Amostra Filtrada**
- [ ] Tabela de diagnóstico lista nomes das variáveis, tipos de dados e valores ausentes por variável
- [ ] Controle deslizante ajusta a quantidade de linhas exibidas na prévia da tabela
- [ ] Caixa de seleção permite alternar entre a prévia limitada e a tabela completa
- [ ] Comportamento coberto por testes automatizados (função diagnóstica e `AppTest`)
