# 01: Base de dados, ambiente, navegação lateral e filtros integrados

**What to build:** Disponibilizar a **Base Bruta** validada, o ambiente de execução com dependências instaladas e a espinha dorsal da aplicação Streamlit: *Página inicial* com título, subtítulo, descrição da base, separador e orientação inicial; menu lateral de navegação entre as 6 seções; os 5 **Filtros Categóricos** combinados com botão *Resetar filtros*; tratamento defensivo de **Amostra Filtrada** vazia; e a suíte inicial de testes automatizados (funções puras e `AppTest`).

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [ ] **Base Bruta** baixada e validada com 1.000 registros e as 8 colunas originais esperadas
- [ ] Dependências principais e de teste instaladas e executáveis no ambiente
- [ ] *Página inicial* renderiza título, subtítulo, descrição em Markdown, separador visual e orientação inicial
- [ ] Barra lateral permite navegar entre as 6 seções via seletor de rádio e aplicar os 5 **Filtros Categóricos** simultaneamente
- [ ] Botão *Resetar filtros* restaura todas as categorias em todos os **Filtros Categóricos**
- [ ] **Amostra Filtrada** vazia exibe aviso claro sem gerar exceções
- [ ] Testes automatizados cobrem carregamento, filtragem isolada/combinada/vazia e smoke test da interface
