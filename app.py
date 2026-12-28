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
    """Carrega a Base Bruta em CSV e valida a presença das colunas esperadas."""
    caminho_arquivo = Path(caminho)
    if not caminho_arquivo.exists():
        raise FileNotFoundError(
            f"Arquivo da Base Bruta não encontrado: {caminho_arquivo}"
        )

    df = pd.read_csv(caminho_arquivo)
    ausentes = [col for col in COLUNAS_ESPERADAS if col not in df.columns]
    if ausentes:
        raise ValueError(
            f"Colunas esperadas ausentes na Base Bruta: {', '.join(ausentes)}"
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
        "Filtros Categóricos. Todos os indicadores, gráficos e conclusões serão atualizados "
        "automaticamente conforme a Amostra Filtrada."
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

    rotulo_para_coluna = {rotulo: coluna for coluna, rotulo in DISCIPLINAS.items()}
    disciplina_rotulo = st.selectbox(
        "Selecione a Disciplina para os indicadores em destaque:",
        options=list(rotulo_para_coluna.keys()),
    )
    coluna_selecionada = rotulo_para_coluna[disciplina_rotulo]
    stats = calcular_estatisticas(df_filtrado[coluna_selecionada])

    if len(df_filtrado) == 1:
        st.info(
            "A Amostra Filtrada contém apenas 1 registro: variância amostral e desvio padrão "
            "amostral exigem pelo menos 2 observações e são exibidos como N/A."
        )

    st.subheader(f"Indicadores de {disciplina_rotulo}")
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


def _rotulo_para_coluna_disciplina() -> dict[str, str]:
    return {rotulo: coluna for coluna, rotulo in DISCIPLINAS.items()}


def construir_grafico_barras_medias(df: pd.DataFrame) -> plt.Figure:
    """Constrói gráfico de barras comparando as médias das três Disciplinas."""
    medias = df[list(DISCIPLINAS.keys())].mean()
    rotulos = [DISCIPLINAS[col] for col in medias.index]
    valores = medias.values

    fig, ax = plt.subplots(figsize=(7, 4))
    cores = ["#2563EB", "#0D9488", "#D97706"]
    barras = ax.bar(rotulos, valores, color=cores, width=0.55)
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
    rotulo_para_coluna = _rotulo_para_coluna_disciplina()
    rotulos_disciplinas = list(rotulo_para_coluna.keys())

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
    col_dist = rotulo_para_coluna[disciplina_dist]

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
            rotulo_para_coluna[disc_x],
            rotulo_para_coluna[disc_y],
        )
    )

    matriz_corr = calcular_matriz_correlacao(df_filtrado)
    st.subheader("Matriz de correlação de Pearson")
    st.dataframe(matriz_corr.round(4), use_container_width=True)

    if len(df_filtrado) < 2 or matriz_corr.isna().all().all():
        st.warning(
            "É necessário haver pelo menos 2 registros com variação nas notas na Amostra Filtrada "
            "para gerar o mapa de correlação."
        )
    else:
        _exibir_figura(construir_mapa_correlacao(matriz_corr))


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

    if secao == "Exploração dos dados":
        renderizar_exploracao_dados(df_filtrado)
        return

    if secao == "Estatística descritiva":
        renderizar_estatistica_descritiva(df_filtrado)
        return

    if secao == "Visualização gráfica":
        construir_graficos(df_filtrado)
        return

    st.header(secao)
    st.info("Seção em construção.")


if __name__ == "__main__":
    main()
