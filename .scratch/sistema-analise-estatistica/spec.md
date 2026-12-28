Status: ready-for-agent

# Especificação — Sistema Web de Análise Estatística de Desempenho Estudantil

## Problem Statement

Uma instituição de ensino possui uma **Base Bruta** em CSV com notas de estudantes em três **Disciplinas** (Matemática, Leitura e Escrita) e cinco **Variáveis Categóricas** de perfil, mas precisa disponibilizar uma ferramenta acessível para pessoas sem conhecimento de programação explorarem a qualidade dos dados, aplicarem recortes combinados, consultarem medidas descritivas, visualizarem distribuições e relações, compararem grupos e obterem interpretações estatísticas fundamentadas.

## Solution

Construir um sistema web interativo em Python e Streamlit que carrega a **Base Bruta**, disponibiliza cinco **Filtros Categóricos** combinados na barra lateral (com botão de reset) para gerar a **Amostra Filtrada**, e organiza a análise em seis seções navegáveis via menu lateral: *Página inicial*, *Exploração dos dados*, *Estatística descritiva*, *Visualização gráfica*, *Comparação de grupos* e *Conclusões*. Todo indicador, gráfico, **Comparação de Grupos** e **Conclusão Dinâmica** deriva exclusivamente da **Amostra Filtrada** e trata graciosamente cenários de amostra vazia ou com apenas um registro. O projeto inclui também documentação completa de execução e um documento complementar com o relatório inicial de investigação, respostas às questões de reflexão e roteiro de apresentação do estudo dirigido.

## User Stories

1. Como usuário sem conhecimento de programação, quero visualizar uma página inicial com título, subtítulo, breve descrição da **Base Bruta**, separador visual e orientação inicial de uso, para entender imediatamente o propósito do sistema e como navegá-lo.
2. Como usuário, quero navegar entre as seis seções do sistema (*Página inicial*, *Exploração dos dados*, *Estatística descritiva*, *Visualização gráfica*, *Comparação de grupos* e *Conclusões*) pela barra lateral, para acessar cada análise sem poluição visual.
3. Como usuário, quero filtrar a **Base Bruta** por cinco **Filtros Categóricos** combinados (*Gênero*, *Grupo étnico*, *Escolaridade dos responsáveis*, *Tipo de alimentação* e *Curso preparatório*), selecionando uma ou mais categorias em cada um, para analisar subgrupos específicos de estudantes.
4. Como usuário, quero clicar em um botão *Resetar filtros* na barra lateral, para restaurar rapidamente todos os **Filtros Categóricos** ao estado inicial com todas as categorias selecionadas.
5. Como usuário, quero ver um aviso claro quando a combinação de filtros produzir uma **Amostra Filtrada** vazia, para compreender por que nenhum indicador ou gráfico pode ser exibido sem que a aplicação quebre.
6. Como analista, quero ver na seção *Exploração dos dados* a quantidade total de registros, a quantidade de colunas, o total de duplicados e uma tabela detalhada com nomes das variáveis, tipos de dados e contagem de valores ausentes, para diagnosticar a qualidade da base.
7. Como analista, quero controlar por meio de um controle deslizante (*slider*) quantos registros iniciais visualizar na tabela e alternar com uma caixa de seleção (*checkbox*) a exibição da tabela completa, para inspecionar os dados no nível de detalhe desejado.
8. Como analista, quero selecionar uma **Disciplina** na seção *Estatística descritiva* e visualizar cartões de destaque (*média, mediana, desvio padrão amostral, mínimo e máximo*) em colunas, para apreender rapidamente o resumo da **Amostra Filtrada**.
9. Como analista, quero consultar uma tabela do **Painel Estatístico** contendo todas as onze medidas descritivas (*média, mediana, moda, mínimo, máximo, amplitude, variância amostral, desvio padrão amostral, primeiro quartil, segundo quartil e terceiro quartil*) comparando as três **Disciplinas** lado a lado, para contrastar tendências centrais e dispersões.
10. Como analista, quero que a moda exiba claramente todos os valores empatados em distribuições multimodais (e sinalize ausência de moda ou amostra insuficiente quando aplicável), para não perder informação estatística.
11. Como analista, quero que amostras com apenas um registro exibam `N/A` nas medidas amostrais indefinidas (variância amostral, desvio padrão amostral e correlação) com um aviso explicativo, para evitar erros ou interpretações incorretas.
12. Como analista, quero visualizar um gráfico de barras comparando as médias das três **Disciplinas** na **Amostra Filtrada**, para identificar visualmente onde o desempenho médio é maior ou menor.
13. Como analista, quero escolher uma **Disciplina** e ajustar por *slider* a quantidade de intervalos (*bins*) de um histograma, para inspecionar forma, concentração e assimetria da distribuição das notas.
14. Como analista, quero visualizar o boxplot da **Disciplina** selecionada e também um gráfico comparativo com os boxplots das três **Disciplinas** lado a lado, para avaliar medianas, amplitudes interquartílicas e possíveis valores discrepantes.
15. Como analista, quero escolher duas **Disciplinas** por meio de dois seletores e visualizar um gráfico de dispersão entre elas, para explorar tendências lineares e observações afastadas do padrão geral.
16. Como analista, quero visualizar a matriz de correlação de Pearson em tabela e um mapa de correlação colorido com nomes das **Disciplinas**, barra de cores, coeficientes anotados em cada célula e título explicativo, para quantificar a força da associação linear entre as notas.
17. Como analista, quero ver na seção *Comparação de grupos* as médias das três **Disciplinas** e a contagem de estudantes agrupadas por *Curso preparatório* e por *Gênero*, com gráficos de barras agrupadas e leitura descritiva, para investigar diferenças de desempenho entre grupos.
18. Como analista, quero escolher dinamicamente a **Variável Categórica** de agrupamento na **Comparação de Grupos** (*Gênero*, *Escolaridade dos responsáveis*, *Tipo de alimentação*, *Curso preparatório* e *Grupo étnico*), para explorar recortes além dos dois exemplos iniciais.
19. Como usuário, quero consultar na seção *Conclusões* pelo menos três **Conclusões Dinâmicas** atualizadas conforme a **Amostra Filtrada** — abordando melhor desempenho médio, variação por curso preparatório e maior correlação — cada uma com resultado estatístico observado, interpretação, implicação prática e limitação, para fundamentar decisões pedagógicas sem confundir correlação com causalidade.
20. Como estudante entregando o estudo dirigido, quero documentação clara de instalação, execução e funcionalidades, além de um guia com o relatório de investigação inicial, respostas às questões de reflexão e roteiro de apresentação de 10–15 minutos, para entregar e apresentar o projeto com domínio dos conceitos.

## Implementation Decisions

- **Estrutura autocontida e modular**: Toda a lógica de dados, filtragem, estatística, gráficos e conclusões será organizada em funções puras e coesas dentro do módulo principal da aplicação Streamlit, preservando a estrutura enxuta exigida na raiz do projeto (aplicação principal, arquivo CSV da **Base Bruta**, lista de dependências e README).
- **Navegação e controles laterais**: A navegação entre as seis seções usará seletor de rádio na barra lateral; logo abaixo ficarão os cinco **Filtros Categóricos** com seleção múltipla (iniciando com todas as categorias selecionadas) e um botão para restaurar os filtros ao padrão.
- **Rotulagem em português**: A **Base Bruta** mantém os nomes originais das colunas no carregamento e na tabela bruta, mas toda a interface (títulos, seletores, eixos de gráficos, tabelas estatísticas e legendas) apresenta rótulos claros em português.
- **Cálculos estatísticos**: Variância e desvio padrão serão calculados como medidas amostrais (`ddof=1`); quartis Q1, Q2 e Q3 via quantis 0,25, 0,50 e 0,75; amplitude como máximo menos mínimo; moda formatada listando todos os valores mais frequentes em caso de empate (ou indicando ausência de repetição quando cada valor ocorre uma única vez em amostra com mais de um elemento).
- **Higiene gráfica com Matplotlib**: Todas as figuras Matplotlib serão criadas explicitamente via `subplots`, renderizadas no Streamlit e encerradas imediatamente após exibição para evitar vazamento de memória entre reruns; o mapa de correlação utilizará `imshow()` com escala de cores, rótulos das **Disciplinas**, coeficientes numéricos anotados e título.
- **Conclusões Dinâmicas**: Recalculadas a cada alteração de filtro diretamente a partir da **Amostra Filtrada**, com mensagens defensivas quando algum grupo do curso preparatório estiver ausente no recorte ou quando não houver registros suficientes para correlação.
- **Base Bruta**: Obtida do conjunto público padrão *Students Performance in Exams* (1.000 registros e 8 colunas exatas) e validada no carregamento contra o esquema esperado.
- **Material complementar**: Relatório inicial da Etapa 1.1, respostas comentadas das questões de reflexão e roteiro de apresentação ficarão em documento separado na pasta de documentação, mantendo a raiz do projeto fiel ao layout exigido.

## Testing Decisions

- **Princípio**: Testar comportamento observável e invariantes estatísticos/visuais, nunca detalhes internos de implementação.
- **Seam principal (E2E de interface)**: Testes automatizados com o executor nativo de testes do Streamlit (`AppTest`) carregando a aplicação completa, percorrendo as seis seções, aplicando filtros isolados e combinados, acionando *Resetar filtros* e simulando **Amostra Filtrada** vazia, verificando ausência de exceções e presença dos elementos esperados.
- **Seam de domínio (funções puras)**: Testes automatizados com `pytest` sobre as funções de carregamento, filtragem combinada, cálculo do **Painel Estatístico** (incluindo moda multimodal, amostra com 0 registros e amostra com 1 registro), matriz de correlação, **Comparação de Grupos**, geração das figuras Matplotlib e montagem das **Conclusões Dinâmicas**.
- **Arte prévia**: Projeto novo sem suíte anterior; a suíte criada estabelece a linha de base de testes e validação contínua do repositório.

## Out of Scope

- Testes de hipótese inferenciais (como teste *t*, ANOVA ou *p*-valor) — o estudo dirigido foca em estatística descritiva e explicitamente ressalta a diferença entre diferença observada e significância estatística.
- Upload arbitrário de CSVs com esquemas diferentes de *Students Performance in Exams*.
- Persistência em banco de dados, autenticação de usuários ou deploy em nuvem.

## Further Notes

- As seis seções e todos os desafios adicionais previstos no PDF de referência (checkbox de tabela completa, função estatística reutilizável, boxplots comparativos das três **Disciplinas** e seletor de **Variável Categórica** na **Comparação de Grupos**) fazem parte integral do escopo.
- O README conterá um placeholder destacado para a identificação do estudante caso ainda não tenha sido fornecida.
