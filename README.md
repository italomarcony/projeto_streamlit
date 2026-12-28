# Sistema Web para Análise Estatística de Desempenho Estudantil

## Objetivo da aplicação

Disponibilizar um sistema web interativo em Python e Streamlit que transforma a base CSV *Students Performance in Exams* em uma ferramenta acessível de exploração, filtragem combinada, estatística descritiva, visualização gráfica, comparação entre grupos e conclusões fundamentadas — utilizável por pessoas sem conhecimento de programação.

## Descrição da base de dados

- **Nome:** *Students Performance in Exams* (`StudentsPerformance.csv`)
- **Origem:** [Kaggle — spscientist/students-performance-in-exams](https://www.kaggle.com/datasets/spscientist/students-performance-in-exams)
- **Dimensões:** 1.000 registros (estudantes) e 8 variáveis, sem valores ausentes e sem registros duplicados.
- **Variáveis Categóricas (qualitativas):**
  - `gender` (nominal): gênero do estudante (`female`, `male`)
  - `race/ethnicity` (nominal): grupo étnico (`group A` a `group E`)
  - `parental level of education` (ordinal): escolaridade dos responsáveis (`some high school`, `high school`, `some college`, `associate's degree`, `bachelor's degree`, `master's degree`)
  - `lunch` (nominal): tipo de alimentação (`standard`, `free/reduced`)
  - `test preparation course` (nominal): participação em curso preparatório (`none`, `completed`)
- **Disciplinas (quantitativas discretas, escala de 0 a 100):**
  - `math score`: nota de Matemática
  - `reading score`: nota de Leitura
  - `writing score`: nota de Escrita

## Tecnologias utilizadas

- **Python 3.12+**
- **Streamlit** (interface web interativa e controles)
- **Pandas** (leitura, filtragem, agrupamento e tabelas)
- **NumPy** (quartis e suporte numérico)
- **Matplotlib** (gráficos de barras, histogramas, boxplots, dispersão e mapa de correlação com `imshow()`)
- **Pytest** (testes automatizados de domínio e interface via `streamlit.testing.v1.AppTest`)

## Instruções de instalação

1. Acesse a pasta do projeto:
   ```bash
   cd projeto_streamlit
   ```
2. (Opcional, recomendado) Crie e ative um ambiente virtual:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # No Windows: .venv\Scripts\activate
   ```
3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

## Comando de execução

```bash
streamlit run app.py
```

Para rodar os testes automatizados (requer `pytest`):

```bash
pip install pytest
PYTHONPATH=. pytest -v
```

## Descrição das funcionalidades

- **Navegação lateral e Filtros Categóricos integrados:** menu lateral (`st.sidebar.radio`) entre as 6 seções, 5 filtros combinados (`st.sidebar.multiselect`) que atualizam dinamicamente a **Amostra Filtrada**, botão **Resetar filtros** (`st.sidebar.button`) e tratamento defensivo para amostra vazia ou unitária.
- **Página inicial:** título, subtítulo, descrição da base, separador visual, orientações de uso e resumo quantitativo da **Base Bruta** e da **Amostra Filtrada**.
- **Exploração dos dados:** métricas em colunas (registros, colunas, valores ausentes e duplicados), controle deslizante (*slider*) de linhas exibidas, *checkbox* para tabela completa, diagnóstico por variável e *expander* com categorias únicas.
- **Estatística descritiva (Painel Estatístico):** seletor de **Disciplina**, cartões de destaque em colunas e tabela comparativa com as 11 medidas (*média, mediana, moda multimodal, mínimo, máximo, amplitude, variância amostral, desvio padrão amostral, Q1, Q2 e Q3*).
- **Visualização gráfica:** gráfico de barras das médias, histograma com *slider* de intervalos, boxplot individual e boxplots comparativos das três **Disciplinas**, gráfico de dispersão com dois seletores, matriz de correlação de Pearson e mapa de correlação colorido via `imshow()`.
- **Comparação de grupos:** abas dedicadas para *Curso preparatório*, *Gênero* e seletor interativo para qualquer **Variável Categórica**, exibindo tabela de médias, contagem de estudantes por grupo, gráfico de barras agrupadas e leitura descritiva.
- **Conclusões da Análise:** três **Conclusões Dinâmicas** atualizadas em tempo real conforme os filtros (melhor desempenho médio, variação por curso preparatório e maior correlação), cada uma contendo resultado estatístico observado, interpretação, implicação prática e limitação.

## Estrutura dos arquivos

```text
projeto_streamlit/
├── app.py
├── StudentsPerformance.csv
├── requirements.txt
├── README.md
├── docs/
│   └── estudo_dirigido_respostas.md
└── tests/
    └── test_app.py
```

## Identificação do estudante

- **Nome:** Italo Marcony Souza Silva
- **Matrícula:** 202627050013
- **Curso / Disciplina:** Programação para Análise de Dados em Python — `20262.1.705.1 (EAD)`
- **Matriz / Período:** Matriz 972 — 1º Período (EAD)
