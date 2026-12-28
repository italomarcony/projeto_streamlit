from pathlib import Path
from typing import Mapping, Sequence

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

DATASET_PADRAO = Path(__file__).resolve().parent / "StudentsPerformance.csv"

DISCIPLINAS: dict[str, str] = {
    "math score": "Matemática",
    "reading score": "Leitura",
    "writing score": "Escrita",
}

VARIAVEIS_CATEGORICAS: dict[str, str] = {
    "gender": "Gênero",
    "race/ethnicity": "Grupo étnico",
    "parental level of education": "Escolaridade dos responsáveis",
    "lunch": "Tipo de alimentação",
    "test preparation course": "Participação em curso preparatório",
}

ROTULO_PARA_DISCIPLINA: dict[str, str] = {
    rotulo: coluna for coluna, rotulo in DISCIPLINAS.items()
}

ROTULO_PARA_CATEGORICA: dict[str, str] = {
    rotulo: coluna for coluna, rotulo in VARIAVEIS_CATEGORICAS.items()
}

CORES_DISCIPLINAS: list[str] = ["#2563EB", "#0D9488", "#D97706"]

COLUNAS_ESPERADAS: list[str] = list(VARIAVEIS_CATEGORICAS.keys()) + list(
    DISCIPLINAS.keys()
)

SECOES: list[str] = [
    "Página inicial",
    "Exploração dos dados",
    "Estatística descritiva",
    "Visualização gráfica",
    "Comparação de grupos",
    "Conclusões",
]


def carregar_dados(caminho: str | Path = DATASET_PADRAO) -> pd.DataFrame:
    """Carrega a Base Bruta em CSV e valida o esquema exato e os tipos das Disciplinas."""
    caminho_arquivo = Path(caminho)
    if not caminho_arquivo.exists():
        raise FileNotFoundError(
            f"Arquivo da Base Bruta não encontrado: {caminho_arquivo}"
        )

    df = pd.read_csv(caminho_arquivo)
    ausentes = [col for col in COLUNAS_ESPERADAS if col not in df.columns]
    extras = [col for col in df.columns if col not in COLUNAS_ESPERADAS]
    if ausentes or extras:
        detalhes = []
        if ausentes:
            detalhes.append(f"ausentes: {', '.join(ausentes)}")
        if extras:
            detalhes.append(f"inesperadas: {', '.join(extras)}")
        raise ValueError(
            f"Esquema inválido na Base Bruta ({'; '.join(detalhes)})."
        )

    nao_numericas = [
        col for col in DISCIPLINAS if not pd.api.types.is_numeric_dtype(df[col])
    ]
    if nao_numericas:
        raise ValueError(
            f"Colunas de Disciplina devem ser numéricas: {', '.join(nao_numericas)}"
        )

    return df


def aplicar_filtros(
    df: pd.DataFrame, selecoes: Mapping[str, Sequence[str]]
) -> pd.DataFrame:
    """Gera a Amostra Filtrada combinando simultaneamente os Filtros Categóricos."""
    mascara = pd.Series(True, index=df.index)
    for coluna, valores in selecoes.items():
        if coluna in df.columns:
            mascara &= df[coluna].isin(valores)
    return df.loc[mascara].copy()


def _chave_filtro(coluna: str) -> str:
    return f"filtro_{coluna}"


def _resetar_filtros(opcoes_padrao: Mapping[str, list[str]]) -> None:
    for coluna, valores in opcoes_padrao.items():
        st.session_state[_chave_filtro(coluna)] = list(valores)


def renderizar_sidebar(df_bruto: pd.DataFrame) -> tuple[str, pd.DataFrame]:
    """Renderiza navegação lateral, Filtros Categóricos e botão de reset."""
    st.sidebar.title("Navegação e Filtros")
    secao = st.sidebar.radio("Escolha a seção:", SECOES)

    st.sidebar.divider()
    st.sidebar.subheader("Filtros Categóricos")

    opcoes_padrao: dict[str, list[str]] = {
        coluna: sorted(df_bruto[coluna].dropna().unique().tolist())
        for coluna in VARIAVEIS_CATEGORICAS
    }

    for coluna, opcoes in opcoes_padrao.items():
        chave = _chave_filtro(coluna)
        if chave not in st.session_state:
            st.session_state[chave] = list(opcoes)

    st.sidebar.button(
        "Resetar filtros",
        on_click=_resetar_filtros,
        args=(opcoes_padrao,),
        use_container_width=True,
    )

    selecoes: dict[str, list[str]] = {}
    for coluna, rotulo in VARIAVEIS_CATEGORICAS.items():
        selecoes[coluna] = st.sidebar.multiselect(
            rotulo,
            options=opcoes_padrao[coluna],
            key=_chave_filtro(coluna),
        )

    df_filtrado = aplicar_filtros(df_bruto, selecoes)
    st.sidebar.caption(
        f"Amostra Filtrada: **{len(df_filtrado)}** de **{len(df_bruto)}** estudantes."
    )
    return secao, df_filtrado


def renderizar_pagina_inicial(
    df_bruto: pd.DataFrame, df_filtrado: pd.DataFrame
) -> None:
    """Renderiza a Página inicial com contexto, descrição da base e orientações."""
    st.title("📊 Sistema Web de Análise Estatística")
    st.subheader(
        "Exploração interativa do desempenho estudantil em Matemática, Leitura e Escrita"
    )
    st.markdown(
        """
        Esta aplicação transforma a **Base Bruta** *Students Performance in Exams*
        (`StudentsPerformance.csv`) em uma ferramenta interativa de análise estatística,
        permitindo que qualquer pessoa explore qualidade dos dados, medidas descritivas,
        gráficos, comparações entre grupos e conclusões fundamentadas sem programar.

        **Variáveis disponíveis na Base Bruta:**
        - **Variáveis Categóricas (perfil):** Gênero (`gender`), Grupo étnico (`race/ethnicity`),
          Escolaridade dos responsáveis (`parental level of education`), Tipo de alimentação (`lunch`)
          e Participação em curso preparatório (`test preparation course`).
        - **Disciplinas (notas de 0 a 100):** Matemática (`math score`), Leitura (`reading score`)
          e Escrita (`writing score`).
        """
    )
    st.divider()
    st.info(
        "Use a barra lateral à esquerda para navegar entre as seis seções e combinar os cinco "
        "Filtros Categóricos. Todo o Painel Estatístico, os gráficos, a Comparação de Grupos e "
        "as Conclusões Dinâmicas serão atualizados automaticamente conforme a Amostra Filtrada."
    )

    col1, col2, col3 = st.columns(3)
    col1.metric("Estudantes na Base Bruta", len(df_bruto))
    col2.metric("Estudantes na Amostra Filtrada", len(df_filtrado))
    col3.metric("Disciplinas Avaliadas", len(DISCIPLINAS))


def resumir_qualidade_dados(df: pd.DataFrame) -> pd.DataFrame:
    """Produz diagnóstico de variáveis, tipos de dados, valores ausentes e cardinalidade."""
    rotulos = {**VARIAVEIS_CATEGORICAS, **DISCIPLINAS}
    linhas = []
    for coluna in df.columns:
        linhas.append(
            {
                "Variável": coluna,
                "Descrição": rotulos.get(coluna, coluna),
                "Tipo": str(df[coluna].dtype),
                "Valores ausentes": int(df[coluna].isna().sum()),
                "Valores únicos": int(df[coluna].nunique(dropna=True)),
            }
        )
    return pd.DataFrame(linhas)


def renderizar_exploracao_dados(df_filtrado: pd.DataFrame) -> None:
    """Renderiza a seção Exploração dos dados com diagnóstico, slider e tabela completa."""
    st.header("Exploração dos dados")

    total_linhas, total_colunas = df_filtrado.shape
    total_ausentes = int(df_filtrado.isna().sum().sum())
    total_duplicados = int(df_filtrado.duplicated().sum())

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Registros", total_linhas)
    col2.metric("Colunas", total_colunas)
    col3.metric("Valores ausentes", total_ausentes)
    col4.metric("Registros duplicados", total_duplicados)

    st.subheader("Visualização dos registros")
    mostrar_completa = st.checkbox("Mostrar tabela completa", value=False)

    if mostrar_completa:
        st.dataframe(df_filtrado, use_container_width=True)
    elif total_linhas <= 1:
        st.info("A Amostra Filtrada possui apenas 1 registro.")
        st.dataframe(df_filtrado, use_container_width=True)
    else:
        limite_max = min(50, total_linhas)
        limite_min = 5 if limite_max >= 5 else 1
        padrao = min(10, limite_max)
        if limite_min < limite_max:
            quantidade = st.slider(
                "Quantidade de registros",
                min_value=limite_min,
                max_value=limite_max,
                value=padrao,
            )
            st.dataframe(df_filtrado.head(quantidade), use_container_width=True)
        else:
            st.dataframe(df_filtrado, use_container_width=True)

    st.subheader("Estrutura e qualidade das variáveis")
    st.dataframe(
        resumir_qualidade_dados(df_filtrado),
        use_container_width=True,
        hide_index=True,
    )

    with st.expander("Categorias presentes nas Variáveis Categóricas"):
        for coluna, rotulo in VARIAVEIS_CATEGORICAS.items():
            valores = sorted(df_filtrado[coluna].dropna().unique().tolist())
            st.write(f"**{rotulo}** (`{coluna}`): {', '.join(valores)}")


def _formatar_numero(valor: float | None) -> str:
    if valor is None or pd.isna(valor):
        return "N/A"
    return f"{valor:.2f}"


def _formatar_valor_moda(valor: float) -> str:
    if float(valor).is_integer():
        return str(int(valor))
    return f"{valor:.2f}"


def calcular_estatisticas(serie: pd.Series) -> dict[str, float | str | None]:
    """Calcula as onze medidas descritivas do Painel Estatístico para uma série numérica."""
    limpa = pd.to_numeric(serie, errors="coerce").dropna()
    if limpa.empty:
        return {
            "Média": None,
            "Mediana": None,
            "Moda": "N/A",
            "Mínimo": None,
            "Máximo": None,
            "Amplitude": None,
            "Variância amostral": None,
            "Desvio padrão amostral": None,
            "Primeiro quartil (Q1)": None,
            "Segundo quartil (Q2)": None,
            "Terceiro quartil (Q3)": None,
        }

    contagens = limpa.value_counts()
    freq_max = int(contagens.iloc[0])
    if len(limpa) > 1 and freq_max == 1:
        moda_str = "Sem moda"
    else:
        modas = sorted(contagens[contagens == freq_max].index.tolist())
        moda_str = ", ".join(_formatar_valor_moda(v) for v in modas)

    minimo = float(limpa.min())
    maximo = float(limpa.max())
    variancia = float(limpa.var(ddof=1)) if len(limpa) >= 2 else None
    desvio = float(limpa.std(ddof=1)) if len(limpa) >= 2 else None
    q1, q2, q3 = np.quantile(limpa.to_numpy(dtype=float), [0.25, 0.50, 0.75])

    return {
        "Média": float(limpa.mean()),
        "Mediana": float(limpa.median()),
        "Moda": moda_str,
        "Mínimo": minimo,
        "Máximo": maximo,
        "Amplitude": maximo - minimo,
        "Variância amostral": variancia,
        "Desvio padrão amostral": desvio,
        "Primeiro quartil (Q1)": float(q1),
        "Segundo quartil (Q2)": float(q2),
        "Terceiro quartil (Q3)": float(q3),
    }


def construir_tabela_estatisticas(df: pd.DataFrame) -> pd.DataFrame:
    """Monta tabela comparativa das onze medidas do Painel Estatístico para as três Disciplinas."""
    estatisticas_por_disciplina = {
        rotulo: calcular_estatisticas(df[coluna])
        for coluna, rotulo in DISCIPLINAS.items()
    }
    medidas = list(next(iter(estatisticas_por_disciplina.values())).keys())
    linhas = []
    for medida in medidas:
        linha: dict[str, str] = {"Medida": medida}
        for rotulo, stats in estatisticas_por_disciplina.items():
            valor = stats[medida]
            linha[rotulo] = (
                valor if isinstance(valor, str) else _formatar_numero(valor)
            )
        linhas.append(linha)
    return pd.DataFrame(linhas)


def renderizar_estatistica_descritiva(df_filtrado: pd.DataFrame) -> None:
    """Renderiza a seção Estatística descritiva com seletor de Disciplina, cartões e tabela."""
    st.header("Estatística descritiva")

    disciplina_rotulo = st.selectbox(
        "Selecione a Disciplina para destaque do Painel Estatístico:",
        options=list(ROTULO_PARA_DISCIPLINA.keys()),
    )
    coluna_selecionada = ROTULO_PARA_DISCIPLINA[disciplina_rotulo]
    stats = calcular_estatisticas(df_filtrado[coluna_selecionada])

    if len(df_filtrado) == 1:
        st.info(
            "A Amostra Filtrada contém apenas 1 registro: variância amostral e desvio padrão "
            "amostral exigem pelo menos 2 observações e são exibidos como N/A."
        )

    st.subheader(f"Painel Estatístico em destaque — {disciplina_rotulo}")
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Média", _formatar_numero(stats["Média"]))
    col2.metric("Mediana", _formatar_numero(stats["Mediana"]))
    col3.metric("Desvio padrão", _formatar_numero(stats["Desvio padrão amostral"]))
    col4.metric("Mínimo", _formatar_numero(stats["Mínimo"]))
    col5.metric("Máximo", _formatar_numero(stats["Máximo"]))

    st.subheader("Tabela comparativa — Painel Estatístico das três Disciplinas")
    st.dataframe(
        construir_tabela_estatisticas(df_filtrado),
        use_container_width=True,
        hide_index=True,
    )


def construir_grafico_barras_medias(df: pd.DataFrame) -> plt.Figure:
    """Constrói gráfico de barras comparando as médias das três Disciplinas."""
    medias = df[list(DISCIPLINAS.keys())].mean()
    rotulos = [DISCIPLINAS[col] for col in medias.index]
    valores = medias.values

    fig, ax = plt.subplots(figsize=(7, 4))
    barras = ax.bar(rotulos, valores, color=CORES_DISCIPLINAS, width=0.55)
    ax.set_title("Média das notas por Disciplina")
    ax.set_ylabel("Nota média")
    ax.set_ylim(0, 105)
    ax.grid(axis="y", linestyle="--", alpha=0.35)

    for barra, valor in zip(barras, valores):
        ax.text(
            barra.get_x() + barra.get_width() / 2,
            valor + 1.5,
            f"{valor:.2f}",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
        )

    fig.tight_layout()
    return fig


def construir_histograma(
    df: pd.DataFrame, coluna_disciplina: str, bins: int = 15
) -> plt.Figure:
    """Constrói histograma da distribuição de notas de uma Disciplina."""
    rotulo = DISCIPLINAS[coluna_disciplina]
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(
        df[coluna_disciplina].dropna(),
        bins=bins,
        color="#2563EB",
        edgecolor="white",
        alpha=0.85,
    )
    ax.set_title(f"Distribuição das notas — {rotulo}")
    ax.set_xlabel("Nota")
    ax.set_ylabel("Frequência (número de estudantes)")
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    fig.tight_layout()
    return fig


def construir_boxplot_individual(
    df: pd.DataFrame, coluna_disciplina: str
) -> plt.Figure:
    """Constrói boxplot para a Disciplina selecionada."""
    rotulo = DISCIPLINAS[coluna_disciplina]
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.boxplot(
        df[coluna_disciplina].dropna(),
        tick_labels=[rotulo],
        patch_artist=True,
        boxprops={"facecolor": "#DBEAFE", "color": "#1D4ED8"},
        medianprops={"color": "#DC2626", "linewidth": 2},
    )
    ax.set_title(f"Boxplot das notas — {rotulo}")
    ax.set_ylabel("Nota")
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    fig.tight_layout()
    return fig


def construir_boxplots_comparativos(df: pd.DataFrame) -> plt.Figure:
    """Constrói boxplots das três Disciplinas lado a lado em um único gráfico."""
    dados = [df[col].dropna() for col in DISCIPLINAS]
    rotulos = list(DISCIPLINAS.values())

    fig, ax = plt.subplots(figsize=(7, 4))
    bp = ax.boxplot(
        dados,
        tick_labels=rotulos,
        patch_artist=True,
        medianprops={"color": "#DC2626", "linewidth": 2},
    )
    cores = ["#DBEAFE", "#CCFBF1", "#FEF3C7"]
    for patch, cor in zip(bp["boxes"], cores):
        patch.set_facecolor(cor)

    ax.set_title("Comparação das distribuições (Boxplots das três Disciplinas)")
    ax.set_ylabel("Nota")
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    fig.tight_layout()
    return fig


def construir_grafico_dispersao(
    df: pd.DataFrame, coluna_x: str, coluna_y: str
) -> plt.Figure:
    """Constrói gráfico de dispersão entre duas Disciplinas."""
    rotulo_x = DISCIPLINAS[coluna_x]
    rotulo_y = DISCIPLINAS[coluna_y]

    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.scatter(
        df[coluna_x],
        df[coluna_y],
        alpha=0.6,
        color="#2563EB",
        edgecolors="white",
        linewidths=0.4,
    )
    ax.set_xlabel(rotulo_x)
    ax.set_ylabel(rotulo_y)
    ax.set_title(f"Relação entre as notas: {rotulo_x} vs {rotulo_y}")
    ax.grid(True, linestyle="--", alpha=0.3)
    fig.tight_layout()
    return fig


def calcular_matriz_correlacao(df: pd.DataFrame) -> pd.DataFrame:
    """Calcula a matriz de correlação de Pearson entre as três Disciplinas."""
    corr = df[list(DISCIPLINAS.keys())].corr(method="pearson")
    return corr.rename(index=DISCIPLINAS, columns=DISCIPLINAS)


def construir_mapa_correlacao(matriz_corr: pd.DataFrame) -> plt.Figure:
    """Representa a matriz de correlação por meio de cores usando Matplotlib imshow()."""
    rotulos = list(matriz_corr.columns)
    valores = matriz_corr.to_numpy(dtype=float)

    fig, ax = plt.subplots(figsize=(6, 5))
    imagem = ax.imshow(valores, cmap="coolwarm", vmin=-1.0, vmax=1.0)
    cbar = fig.colorbar(imagem, ax=ax, fraction=0.046, pad=0.04)
    cbar.set_label("Correlação de Pearson (r)")

    ax.set_xticks(range(len(rotulos)))
    ax.set_yticks(range(len(rotulos)))
    ax.set_xticklabels(rotulos)
    ax.set_yticklabels(rotulos)
    ax.set_title("Mapa de correlação entre as Disciplinas")

    for i in range(len(rotulos)):
        for j in range(len(rotulos)):
            val = valores[i, j]
            texto = "N/A" if np.isnan(val) else f"{val:.2f}"
            cor_texto = "white" if not np.isnan(val) and abs(val) > 0.6 else "black"
            ax.text(
                j,
                i,
                texto,
                ha="center",
                va="center",
                color=cor_texto,
                fontweight="bold",
            )

    fig.tight_layout()
    return fig


def _exibir_figura(fig: plt.Figure) -> None:
    st.pyplot(fig)
    plt.close(fig)


def construir_graficos(df_filtrado: pd.DataFrame) -> None:
    """Renderiza a seção Visualização gráfica completa sobre a Amostra Filtrada."""
    st.header("Visualização gráfica")
    rotulos_disciplinas = list(ROTULO_PARA_DISCIPLINA.keys())

    st.subheader("1. Média das notas por Disciplina")
    _exibir_figura(construir_grafico_barras_medias(df_filtrado))

    st.divider()
    st.subheader("2. Histograma e Boxplot")
    col_ctrl1, col_ctrl2 = st.columns(2)
    disciplina_dist = col_ctrl1.selectbox(
        "Selecione a Disciplina para distribuição:",
        options=rotulos_disciplinas,
        key="dist_disciplina",
    )
    intervalos = col_ctrl2.slider(
        "Quantidade de intervalos do histograma (bins):",
        min_value=5,
        max_value=40,
        value=15,
    )
    col_dist = ROTULO_PARA_DISCIPLINA[disciplina_dist]

    col_g1, col_g2 = st.columns(2)
    with col_g1:
        _exibir_figura(construir_histograma(df_filtrado, col_dist, bins=intervalos))
    with col_g2:
        _exibir_figura(construir_boxplot_individual(df_filtrado, col_dist))

    st.subheader("Comparação das distribuições das três Disciplinas")
    _exibir_figura(construir_boxplots_comparativos(df_filtrado))

    st.divider()
    st.subheader("3. Gráfico de dispersão e Correlação de Pearson")
    col_x_ctrl, col_y_ctrl = st.columns(2)
    disc_x = col_x_ctrl.selectbox(
        "Disciplina do eixo X:",
        options=rotulos_disciplinas,
        index=0,
        key="disp_x",
    )
    disc_y = col_y_ctrl.selectbox(
        "Disciplina do eixo Y:",
        options=rotulos_disciplinas,
        index=1,
        key="disp_y",
    )
    _exibir_figura(
        construir_grafico_dispersao(
            df_filtrado,
            ROTULO_PARA_DISCIPLINA[disc_x],
            ROTULO_PARA_DISCIPLINA[disc_y],
        )
    )

    matriz_corr = calcular_matriz_correlacao(df_filtrado)
    matriz_corr_exibicao = matriz_corr.map(
        lambda valor: "N/A" if pd.isna(valor) else f"{valor:.4f}"
    )
    st.subheader("Matriz de correlação de Pearson")
    st.dataframe(matriz_corr_exibicao, use_container_width=True)

    if len(df_filtrado) < 2 or matriz_corr.isna().all().all():
        st.warning(
            "É necessário haver pelo menos 2 registros com variação nas notas na Amostra Filtrada "
            "para calcular a correlação e gerar o mapa de correlação (valores exibidos como N/A)."
        )
    else:
        _exibir_figura(construir_mapa_correlacao(matriz_corr))


def calcular_comparacao_grupos(
    df: pd.DataFrame, coluna_grupo: str
) -> pd.DataFrame:
    """Agrupa a Amostra Filtrada por uma Variável Categórica com contagem e médias das Disciplinas."""
    rotulo_grupo = VARIAVEIS_CATEGORICAS[coluna_grupo]
    agrupado = df.groupby(coluna_grupo, observed=True)
    medias = agrupado[list(DISCIPLINAS.keys())].mean().rename(columns=DISCIPLINAS)
    contagens = agrupado.size().rename("Estudantes")
    resultado = pd.concat([contagens, medias], axis=1).reset_index()
    return resultado.rename(columns={coluna_grupo: rotulo_grupo})


def construir_grafico_barras_agrupadas(
    df_comp: pd.DataFrame, coluna_rotulo_grupo: str
) -> plt.Figure:
    """Constrói gráfico de barras agrupadas comparando as médias das três Disciplinas por grupo."""
    grupos = df_comp[coluna_rotulo_grupo].astype(str).tolist()
    disciplinas = list(DISCIPLINAS.values())
    x = np.arange(len(grupos))
    largura = 0.25

    fig, ax = plt.subplots(figsize=(max(7, len(grupos) * 1.4), 4.5))
    for indice, (disciplina, cor) in enumerate(zip(disciplinas, CORES_DISCIPLINAS)):
        deslocamento = (indice - 1) * largura
        ax.bar(
            x + deslocamento,
            df_comp[disciplina].to_numpy(dtype=float),
            width=largura,
            label=disciplina,
            color=cor,
        )

    ax.set_title(f"Média das Disciplinas por {coluna_rotulo_grupo}")
    ax.set_ylabel("Nota média")
    ax.set_ylim(0, 105)
    ax.set_xticks(x)
    rotacao = 20 if len(grupos) > 3 else 0
    ax.set_xticklabels(
        grupos, rotation=rotacao, ha="right" if rotacao else "center"
    )
    ax.legend(title="Disciplina")
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    fig.tight_layout()
    return fig


def gerar_interpretacao_grupos(df_comp: pd.DataFrame, rotulo_grupo: str) -> str:
    """Produz leitura descritiva da Comparação de Grupos destacando médias e tamanhos amostrais."""
    if len(df_comp) == 1:
        grupo_unico = df_comp.iloc[0]
        return (
            f"A Amostra Filtrada contém apenas o grupo **{grupo_unico[rotulo_grupo]}** "
            f"({int(grupo_unico['Estudantes'])} estudantes), portanto não há outro grupo "
            f"para comparação direta em **{rotulo_grupo}**."
        )

    partes = []
    for disciplina in DISCIPLINAS.values():
        idx_max = df_comp[disciplina].idxmax()
        idx_min = df_comp[disciplina].idxmin()
        melhor = df_comp.loc[idx_max]
        menor = df_comp.loc[idx_min]
        diferenca = float(melhor[disciplina] - menor[disciplina])
        partes.append(
            f"- **{disciplina}**: maior média em **{melhor[rotulo_grupo]}** "
            f"({melhor[disciplina]:.2f}, n={int(melhor['Estudantes'])}) e menor em "
            f"**{menor[rotulo_grupo]}** ({menor[disciplina]:.2f}, n={int(menor['Estudantes'])}) "
            f"— diferença descritiva de **{diferenca:.2f}** pontos."
        )

    return (
        f"Leitura descritiva por **{rotulo_grupo}** na Amostra Filtrada:\n"
        + "\n".join(partes)
        + "\n\n*Nota: diferenças observadas entre médias são descritivas e não garantem "
        "significância estatística nem relação de causalidade.*"
    )


def _renderizar_bloco_comparacao(
    df_filtrado: pd.DataFrame, coluna_grupo: str
) -> None:
    rotulo_grupo = VARIAVEIS_CATEGORICAS[coluna_grupo]
    df_comp = calcular_comparacao_grupos(df_filtrado, coluna_grupo)

    st.dataframe(
        df_comp.style.format(
            {disc: "{:.2f}" for disc in DISCIPLINAS.values()}
        ),
        use_container_width=True,
        hide_index=True,
    )
    _exibir_figura(construir_grafico_barras_agrupadas(df_comp, rotulo_grupo))
    st.markdown(gerar_interpretacao_grupos(df_comp, rotulo_grupo))


def renderizar_comparacao_grupos(df_filtrado: pd.DataFrame) -> None:
    """Renderiza a seção Comparação de grupos com Curso preparatório, Gênero e seletor dinâmico."""
    st.header("Comparação de grupos")

    aba_prep, aba_genero, aba_dinamica = st.tabs(
        [
            "Curso preparatório",
            "Gênero",
            "Explorar outra Variável Categórica",
        ]
    )

    with aba_prep:
        st.subheader("Comparação por Participação em curso preparatório")
        _renderizar_bloco_comparacao(df_filtrado, "test preparation course")

    with aba_genero:
        st.subheader("Comparação por Gênero")
        _renderizar_bloco_comparacao(df_filtrado, "gender")

    with aba_dinamica:
        st.subheader("Comparação interativa por Variável Categórica")
        escolha = st.selectbox(
            "Escolha a Variável Categórica de agrupamento:",
            options=list(ROTULO_PARA_CATEGORICA.keys()),
            key="comparacao_variavel_categorica",
        )
        _renderizar_bloco_comparacao(df_filtrado, ROTULO_PARA_CATEGORICA[escolha])


def _descrever_correlacao(d1: str, d2: str, r: float) -> tuple[str, str]:
    """Retorna (interpretacao, implicacao) coerentes com o sinal e magnitude de r."""
    if r >= 0.7:
        return (
            f"O coeficiente r = {r:.2f} indica uma associação linear forte e positiva: "
            f"estudantes com notas mais altas em {d1} tendem a apresentar notas mais altas em {d2}.",
            f"Ações pedagógicas integradas envolvendo {d1} e {d2} podem beneficiar "
            "habilidades compartilhadas de compreensão e expressão.",
        )
    if r > 0:
        return (
            f"O coeficiente r = {r:.2f} indica uma associação linear positiva moderada/fraca: "
            f"notas mais altas em {d1} tendem a acompanhar notas mais altas em {d2}.",
            f"Vale acompanhar {d1} e {d2} em conjunto, observando também outros fatores de desempenho.",
        )
    if r == 0:
        return (
            f"O coeficiente r = {r:.2f} indica ausência de associação linear entre {d1} e {d2} "
            "na Amostra Filtrada atual.",
            f"Intervenções em {d1} e {d2} devem ser planejadas de forma independente para este subgrupo.",
        )
    intensidade = "forte e negativa" if r <= -0.7 else "negativa"
    return (
        f"O coeficiente r = {r:.2f} indica uma associação linear {intensidade} na Amostra Filtrada: "
        f"notas mais altas em {d1} tendem a vir acompanhadas de notas mais baixas em {d2}.",
        f"Investigue por que este subgrupo apresenta desempenho inverso entre {d1} e {d2} antes de "
        "desenhar intervenções conjuntas.",
    )


def construir_conclusoes(df: pd.DataFrame) -> list[dict[str, str]]:
    """Gera as três Conclusões Dinâmicas obrigatórias a partir da Amostra Filtrada."""
    n = len(df)
    medias = {
        rotulo: float(df[coluna].mean()) for coluna, rotulo in DISCIPLINAS.items()
    }
    ordenadas = sorted(medias.items(), key=lambda par: par[1], reverse=True)
    melhor_disc, melhor_media = ordenadas[0]
    menor_disc, menor_media = ordenadas[-1]
    resumo_medias = ", ".join(f"{disc}: {val:.2f}" for disc, val in ordenadas)

    conclusao_1 = {
        "titulo": "1. Disciplina com melhor desempenho médio",
        "resultado": (
            f"Na Amostra Filtrada (n={n}), **{melhor_disc}** apresenta a maior média "
            f"({melhor_media:.2f}), seguida por {ordenadas[1][0]} ({ordenadas[1][1]:.2f}) "
            f"e {menor_disc} ({menor_media:.2f}) — diferença de {melhor_media - menor_media:.2f} "
            f"pontos entre a maior e a menor média ({resumo_medias})."
        ),
        "interpretacao": (
            f"Em termos descritivos, os estudantes da amostra atual obtiveram desempenho "
            f"médio superior em {melhor_disc} em comparação a {menor_disc}."
        ),
        "implicacao": (
            f"A instituição pode priorizar oficinas de reforço e acompanhamento pedagógico "
            f"focados em {menor_disc}, onde a média observada é mais baixa."
        ),
        "limitacao": (
            "A média aritmética é sensível a notas extremas e não revela sozinha a dispersão "
            "ou assimetria; recomenda-se cruzar esta leitura com mediana e boxplot."
        ),
    }

    rotulo_prep = VARIAVEIS_CATEGORICAS["test preparation course"]
    comp_prep = calcular_comparacao_grupos(df, "test preparation course")
    grupos_prep = set(comp_prep[rotulo_prep])
    if {"completed", "none"} <= grupos_prep:
        linha_comp = comp_prep[comp_prep[rotulo_prep] == "completed"].iloc[0]
        linha_none = comp_prep[comp_prep[rotulo_prep] == "none"].iloc[0]
        diffs = {
            disc: float(linha_comp[disc] - linha_none[disc])
            for disc in DISCIPLINAS.values()
        }
        resumo_diffs = ", ".join(
            f"{disc}: {linha_comp[disc]:.2f} vs {linha_none[disc]:.2f} ({diffs[disc]:+.2f})"
            for disc in DISCIPLINAS.values()
        )
        positivas = [disc for disc, d in diffs.items() if d > 0]
        negativas = [disc for disc, d in diffs.items() if d < 0]

        if len(positivas) == len(diffs):
            interp_prep = (
                "Na Amostra Filtrada atual, estudantes que concluíram o curso preparatório "
                "apresentam médias superiores em todas as três Disciplinas."
            )
            implic_prep = (
                "Ampliar o acesso e o incentivo à conclusão do curso preparatório surge como "
                "uma hipótese promissora para elevar o desempenho geral dos estudantes."
            )
        elif len(negativas) == len(diffs):
            interp_prep = (
                "Neste subgrupo filtrado, estudantes que não concluíram o curso preparatório "
                "apresentam médias superiores nas três Disciplinas, invertendo o padrão geral."
            )
            implic_prep = (
                "Avalie o tamanho reduzido deste subgrupo e fatores específicos de perfil antes "
                "de tomar decisões sobre o curso preparatório neste segmento."
            )
        else:
            interp_prep = (
                "O contraste entre concluir ou não o curso preparatório varia conforme a "
                "Disciplina nesta Amostra Filtrada (resultado misto entre as três áreas)."
            )
            implic_prep = (
                "Examine separadamente em quais Disciplinas o curso preparatório se associa "
                "a médias mais altas para direcionar ajustes no conteúdo preparatório."
            )

        conclusao_2 = {
            "titulo": "2. Desempenho por participação no curso preparatório",
            "resultado": (
                f"Estudantes que concluíram o curso preparatório (n={int(linha_comp['Estudantes'])}) "
                f"versus os que não concluíram (n={int(linha_none['Estudantes'])}): {resumo_diffs}."
            ),
            "interpretacao": interp_prep,
            "implicacao": implic_prep,
            "limitacao": (
                "Como a base é observacional (sem sorteio aleatório), não é possível afirmar "
                "causalidade: fatores de confusão como motivação prévia, apoio familiar ou "
                "condições socioeconômicas podem influenciar tanto a inscrição quanto as notas."
            ),
        }
    else:
        grupo_presente = comp_prep.iloc[0]
        nome_grupo = grupo_presente[rotulo_prep]
        conclusao_2 = {
            "titulo": "2. Desempenho por participação no curso preparatório",
            "resultado": (
                f"A Amostra Filtrada contém apenas um grupo de curso preparatório "
                f"(**{nome_grupo}**, n={int(grupo_presente['Estudantes'])}), com médias de "
                f"Matemática {grupo_presente['Matemática']:.2f}, Leitura "
                f"{grupo_presente['Leitura']:.2f} e Escrita {grupo_presente['Escrita']:.2f}."
            ),
            "interpretacao": (
                "Não é possível contrastar estudantes com e sem curso preparatório enquanto "
                "apenas uma categoria estiver selecionada nos Filtros Categóricos."
            ),
            "implicacao": (
                "Selecione tanto 'completed' quanto 'none' no filtro de Participação em curso "
                "preparatório para avaliar o contraste entre os dois grupos."
            ),
            "limitacao": (
                "Mesmo com ambos os grupos presentes, dados observacionais permitem apenas "
                "associação descritiva e não comprovam relação causal."
            ),
        }

    matriz_corr = calcular_matriz_correlacao(df)
    pares = [
        ("Matemática", "Leitura"),
        ("Matemática", "Escrita"),
        ("Leitura", "Escrita"),
    ]
    pares_validos = [
        (a, b, float(matriz_corr.loc[a, b]))
        for a, b in pares
        if not pd.isna(matriz_corr.loc[a, b])
    ]

    if pares_validos:
        pares_validos.sort(key=lambda item: abs(item[2]), reverse=True)
        d1, d2, r_max = pares_validos[0]
        resumo_pares = ", ".join(f"{a}–{b}: r={r:.2f}" for a, b, r in pares_validos)
        interp_corr, implic_corr = _descrever_correlacao(d1, d2, r_max)
        conclusao_3 = {
            "titulo": "3. Disciplinas com maior correlação",
            "resultado": (
                f"O par com maior correlação de Pearson na Amostra Filtrada é **{d1} e {d2}** "
                f"(r = {r_max:.2f}). Todos os pares: {resumo_pares}."
            ),
            "interpretacao": interp_corr,
            "implicacao": implic_corr,
            "limitacao": (
                "Correlação mede apenas associação linear e não demonstra causalidade "
                "entre as Disciplinas; além disso, o coeficiente pode variar em subgrupos "
                "menores ou muito homogêneos."
            ),
        }
    else:
        conclusao_3 = {
            "titulo": "3. Disciplinas com maior correlação",
            "resultado": (
                f"Amostra Filtrada insuficiente (n={n}) ou sem variância nas notas para "
                "calcular a correlação de Pearson entre as Disciplinas."
            ),
            "interpretacao": (
                "O coeficiente de Pearson exige ao menos dois registros com variação nos "
                "valores de cada Disciplina."
            ),
            "implicacao": (
                "Amplie os Filtros Categóricos na barra lateral para restaurar a análise de correlação."
            ),
            "limitacao": (
                "Correlações calculadas em amostras muito pequenas são instáveis e não devem "
                "ser generalizadas."
            ),
        }

    return [conclusao_1, conclusao_2, conclusao_3]


def renderizar_conclusoes(df_filtrado: pd.DataFrame) -> None:
    """Renderiza a seção Conclusões da Análise com Conclusões Dinâmicas."""
    st.header("Conclusões da Análise")
    st.info(
        f"As conclusões abaixo são **Conclusões Dinâmicas**, recalculadas automaticamente "
        f"para a **Amostra Filtrada** atual ({len(df_filtrado)} estudantes)."
    )

    for conclusao in construir_conclusoes(df_filtrado):
        st.subheader(conclusao["titulo"])
        st.markdown(f"**Resultado estatístico observado:** {conclusao['resultado']}")
        st.markdown(f"**Interpretação:** {conclusao['interpretacao']}")
        st.markdown(f"**Possível implicação prática:** {conclusao['implicacao']}")
        st.markdown(f"**Limitação:** {conclusao['limitacao']}")
        st.divider()


def main() -> None:
    st.set_page_config(
        page_title="Sistema de Análise Estatística",
        page_icon="📊",
        layout="wide",
    )

    try:
        df_bruto = carregar_dados(DATASET_PADRAO)
    except (FileNotFoundError, ValueError) as erro:
        st.error(f"Não foi possível carregar a Base Bruta: {erro}")
        return

    secao, df_filtrado = renderizar_sidebar(df_bruto)

    if secao == "Página inicial":
        renderizar_pagina_inicial(df_bruto, df_filtrado)
        if df_filtrado.empty:
            st.warning(
                "Nenhum registro atende à combinação atual de Filtros Categóricos. "
                "Ajuste os filtros ou clique em 'Resetar filtros' na barra lateral."
            )
        return

    if df_filtrado.empty:
        st.header(secao)
        st.warning(
            "Nenhum registro encontrado na Amostra Filtrada para os filtros selecionados. "
            "Selecione ao menos uma categoria em cada filtro ou clique em 'Resetar filtros'."
        )
        return

    renderizadores = {
        "Exploração dos dados": renderizar_exploracao_dados,
        "Estatística descritiva": renderizar_estatistica_descritiva,
        "Visualização gráfica": construir_graficos,
        "Comparação de grupos": renderizar_comparacao_grupos,
        "Conclusões": renderizar_conclusoes,
    }
    renderizadores[secao](df_filtrado)


if __name__ == "__main__":
    main()
