from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

import app as app_module

DATASET_PATH = Path(__file__).resolve().parent.parent / "StudentsPerformance.csv"
APP_PATH = str(Path(__file__).resolve().parent.parent / "app.py")

EXPECTED_COLUMNS = [
    "gender",
    "race/ethnicity",
    "parental level of education",
    "lunch",
    "test preparation course",
    "math score",
    "reading score",
    "writing score",
]


def test_carregar_dados_valida_esquema_base_bruta(tmp_path):
    df = app_module.carregar_dados(DATASET_PATH)

    assert df.shape == (1000, 8)
    assert list(df.columns) == EXPECTED_COLUMNS

    csv_extra = tmp_path / "extra.csv"
    df.head(3).assign(coluna_extra=1).to_csv(csv_extra, index=False)
    with pytest.raises(ValueError, match="inesperadas"):
        app_module.carregar_dados(csv_extra)

    csv_nao_num = tmp_path / "nao_numerico.csv"
    df_ruim = df.head(3).copy()
    df_ruim["math score"] = ["a", "b", "c"]
    df_ruim.to_csv(csv_nao_num, index=False)
    with pytest.raises(ValueError, match="numéricas"):
        app_module.carregar_dados(csv_nao_num)


def test_aplicar_filtros_combina_filtros_categoricos_e_trata_amostra_vazia():
    df = app_module.carregar_dados(DATASET_PATH)

    apenas_feminino = app_module.aplicar_filtros(df, {"gender": ["female"]})
    assert len(apenas_feminino) == 518
    assert set(apenas_feminino["gender"].unique()) == {"female"}

    combinado = app_module.aplicar_filtros(
        df,
        {
            "gender": ["female"],
            "lunch": ["standard"],
            "test preparation course": ["completed"],
        },
    )
    assert len(combinado) > 0
    assert len(combinado) < len(apenas_feminino)
    assert set(combinado["gender"].unique()) == {"female"}
    assert set(combinado["lunch"].unique()) == {"standard"}
    assert set(combinado["test preparation course"].unique()) == {"completed"}

    vazio = app_module.aplicar_filtros(df, {"gender": []})
    assert vazio.empty


def test_interface_pagina_inicial_navegacao_e_filtros():
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()

    assert not at.exception
    assert len(at.title) >= 1
    assert len(at.info) >= 1

    # Menu lateral com as 6 seções
    assert len(at.sidebar.radio) == 1
    assert len(at.sidebar.radio[0].options) == 6

    # 5 Filtros Categóricos na barra lateral
    assert len(at.sidebar.multiselect) == 5

    # Remover todas as categorias de um filtro -> Amostra Filtrada vazia com aviso sem erro
    at.sidebar.multiselect[0].set_value([]).run()
    assert not at.exception
    assert len(at.warning) >= 1

    # Botão Resetar filtros restaura todas as categorias
    assert len(at.sidebar.button) >= 1
    at.sidebar.button[0].click().run()
    assert not at.exception
    assert len(at.sidebar.multiselect[0].value) == len(at.sidebar.multiselect[0].options)


def test_resumir_qualidade_dados_identifica_tipos_e_ausentes():
    df = pd.DataFrame(
        {
            "gender": ["female", "male", None],
            "math score": [70, 80, 90],
        }
    )

    resumo = app_module.resumir_qualidade_dados(df)

    assert list(resumo["Variável"]) == ["gender", "math score"]
    assert resumo.loc[resumo["Variável"] == "gender", "Valores ausentes"].iloc[0] == 1
    assert resumo.loc[resumo["Variável"] == "math score", "Valores ausentes"].iloc[0] == 0


def test_secao_exploracao_dados_slider_e_checkbox_tabela_completa():
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()

    at.sidebar.radio[0].set_value("Exploração dos dados").run()
    assert not at.exception
    assert len(at.metric) >= 3
    assert len(at.slider) == 1
    assert len(at.checkbox) == 1

    # Slider padrão exibe 10 linhas na prévia
    assert len(at.dataframe[0].value) == 10

    # Alterar slider para 25 linhas
    at.slider[0].set_value(25).run()
    assert not at.exception
    assert len(at.dataframe[0].value) == 25

    # Marcar checkbox para mostrar tabela completa (1000 linhas)
    at.checkbox[0].set_value(True).run()
    assert not at.exception
    assert len(at.dataframe[0].value) == 1000


def test_calcular_estatisticas_exemplo_multimodal_e_medidas_amostrais():
    serie = pd.Series([10, 20, 20, 30, 40, 40, 50])
    stats = app_module.calcular_estatisticas(serie)

    assert stats["Média"] == pytest.approx(30.0)
    assert stats["Mediana"] == pytest.approx(30.0)
    assert stats["Moda"] == "20, 40"
    assert stats["Mínimo"] == pytest.approx(10.0)
    assert stats["Máximo"] == pytest.approx(50.0)
    assert stats["Amplitude"] == pytest.approx(40.0)
    assert stats["Variância amostral"] == pytest.approx(200.0)
    assert stats["Desvio padrão amostral"] == pytest.approx(200.0**0.5)
    assert stats["Primeiro quartil (Q1)"] == pytest.approx(20.0)
    assert stats["Segundo quartil (Q2)"] == pytest.approx(30.0)
    assert stats["Terceiro quartil (Q3)"] == pytest.approx(40.0)


def test_calcular_estatisticas_trata_amostra_unitaria_sem_moda_e_vazia():
    unitaria = app_module.calcular_estatisticas(pd.Series([42]))
    assert unitaria["Média"] == pytest.approx(42.0)
    assert unitaria["Amplitude"] == pytest.approx(0.0)
    assert unitaria["Variância amostral"] is None
    assert unitaria["Desvio padrão amostral"] is None
    assert unitaria["Moda"] == "42"

    sem_repeticao = app_module.calcular_estatisticas(pd.Series([10, 20, 30]))
    assert sem_repeticao["Moda"] == "Sem moda"

    vazia = app_module.calcular_estatisticas(pd.Series([], dtype=float))
    assert vazia["Média"] is None
    assert vazia["Moda"] == "N/A"


def test_secao_estatistica_descritiva_seletor_cartoes_e_tabela():
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()

    at.sidebar.radio[0].set_value("Estatística descritiva").run()
    assert not at.exception
    assert len(at.selectbox) == 1
    assert len(at.metric) == 5
    assert len(at.dataframe) == 1
    assert len(at.dataframe[0].value) == 11

    media_matematica = at.metric[0].value
    at.selectbox[0].set_value("Leitura").run()
    assert not at.exception
    assert at.metric[0].value != media_matematica


def test_construir_figuras_e_correlacao_pearson():
    import matplotlib.pyplot as plt

    df = app_module.carregar_dados(DATASET_PATH)

    fig_barras = app_module.construir_grafico_barras_medias(df)
    assert len(fig_barras.axes) == 1
    assert len(fig_barras.axes[0].patches) == 3
    plt.close(fig_barras)

    fig_hist = app_module.construir_histograma(df, "math score", bins=12)
    assert len(fig_hist.axes[0].patches) == 12
    plt.close(fig_hist)

    fig_box = app_module.construir_boxplot_individual(df, "reading score")
    assert len(fig_box.axes) == 1
    plt.close(fig_box)

    fig_boxes = app_module.construir_boxplots_comparativos(df)
    assert len(fig_boxes.axes[0].get_xticklabels()) == 3
    plt.close(fig_boxes)

    fig_disp = app_module.construir_grafico_dispersao(df, "math score", "reading score")
    assert fig_disp.axes[0].get_xlabel() == "Matemática"
    assert fig_disp.axes[0].get_ylabel() == "Leitura"
    plt.close(fig_disp)

    corr = app_module.calcular_matriz_correlacao(df)
    assert list(corr.columns) == ["Matemática", "Leitura", "Escrita"]
    assert corr.loc["Leitura", "Escrita"] > corr.loc["Matemática", "Escrita"]
    assert corr.loc["Matemática", "Matemática"] == pytest.approx(1.0)

    fig_mapa = app_module.construir_mapa_correlacao(corr)
    # 1 eixo do mapa + 1 eixo da colorbar; 9 textos anotados na matriz 3x3
    assert len(fig_mapa.axes) == 2
    assert len(fig_mapa.axes[0].texts) == 9
    plt.close(fig_mapa)


def test_secao_visualizacao_grafica_interacoes_e_sem_erros():
    at = AppTest.from_file(APP_PATH, default_timeout=20)
    at.run()

    at.sidebar.radio[0].set_value("Visualização gráfica").run()
    assert not at.exception
    assert len(at.slider) == 1
    assert len(at.selectbox) == 3
    assert len(at.dataframe) == 1

    # Alterar bins do histograma e disciplinas da dispersão
    at.slider[0].set_value(20).run()
    assert not at.exception
    at.selectbox[1].set_value("Leitura").run()
    assert not at.exception
    at.selectbox[2].set_value("Escrita").run()
    assert not at.exception


def test_comparacao_grupos_e_conclusoes_dinamicas():
    import matplotlib.pyplot as plt

    df = app_module.carregar_dados(DATASET_PATH)

    comp = app_module.calcular_comparacao_grupos(df, "test preparation course")
    assert set(comp["Participação em curso preparatório"]) == {"completed", "none"}
    assert int(comp["Estudantes"].sum()) == 1000
    assert list(comp.columns) == [
        "Participação em curso preparatório",
        "Estudantes",
        "Matemática",
        "Leitura",
        "Escrita",
    ]
    media_comp_mat = comp.loc[
        comp["Participação em curso preparatório"] == "completed", "Matemática"
    ].iloc[0]
    media_none_mat = comp.loc[
        comp["Participação em curso preparatório"] == "none", "Matemática"
    ].iloc[0]
    assert media_comp_mat > media_none_mat

    fig = app_module.construir_grafico_barras_agrupadas(
        comp, "Participação em curso preparatório"
    )
    assert len(fig.axes) == 1
    plt.close(fig)

    conclusoes = app_module.construir_conclusoes(df)
    assert len(conclusoes) == 3
    for item in conclusoes:
        assert {"titulo", "resultado", "interpretacao", "implicacao", "limitacao"} <= set(
            item.keys()
        )
    assert "Leitura" in conclusoes[0]["resultado"]
    assert "Escrita" in conclusoes[2]["resultado"]

    # Filtro que mantém apenas um grupo do curso preparatório não quebra conclusões
    so_completed = app_module.aplicar_filtros(
        df, {"test preparation course": ["completed"]}
    )
    conclusoes_parcial = app_module.construir_conclusoes(so_completed)
    assert len(conclusoes_parcial) == 3
    assert "apenas um grupo" in conclusoes_parcial[1]["resultado"].lower()


def test_secoes_comparacao_grupos_e_conclusoes_no_apptest():
    at = AppTest.from_file(APP_PATH, default_timeout=20)
    at.run()

    at.sidebar.radio[0].set_value("Comparação de grupos").run()
    assert not at.exception
    assert len(at.dataframe) >= 1
    assert len(at.selectbox) >= 1

    at.selectbox[0].set_value("Tipo de alimentação").run()
    assert not at.exception

    at.sidebar.radio[0].set_value("Conclusões").run()
    assert not at.exception
    assert len(at.subheader) >= 3


def test_conclusoes_dinamicas_coerentes_em_correlacao_negativa_e_inversao_curso():
    df_invertido = pd.DataFrame(
        {
            "gender": ["female", "male", "female", "male"],
            "race/ethnicity": ["group A"] * 4,
            "parental level of education": ["high school"] * 4,
            "lunch": ["standard"] * 4,
            "test preparation course": ["completed", "completed", "none", "none"],
            "math score": [40, 50, 80, 90],
            "reading score": [90, 80, 50, 40],
            "writing score": [45, 55, 85, 95],
        }
    )

    conclusoes = app_module.construir_conclusoes(df_invertido)
    # Em reading score completed > none, em math/writing completed < none -> resultado misto
    assert "misto" in conclusoes[1]["interpretacao"].lower()
    # Correlação perfeita negativa entre math e reading (r = -1.00)
    assert "negativa" in conclusoes[2]["interpretacao"].lower()
    assert "notas mais baixas" in conclusoes[2]["interpretacao"].lower()


def test_apptest_filtros_isolados_combinados_amostra_vazia_e_unitaria_na():
    at = AppTest.from_file(APP_PATH, default_timeout=20)
    at.run()

    # Filtro isolado em Exploração dos dados
    at.sidebar.radio[0].set_value("Exploração dos dados").run()
    at.sidebar.multiselect[0].set_value(["female"]).run()
    assert not at.exception
    assert at.metric[0].value == "518"

    # Filtros combinados (gender + lunch + test preparation course)
    at.sidebar.multiselect[3].set_value(["standard"]).run()
    at.sidebar.multiselect[4].set_value(["completed"]).run()
    assert not at.exception
    n_combinado = int(at.metric[0].value)
    assert 0 < n_combinado < 518

    # Amostra vazia em seção que não é a Página inicial
    at.sidebar.multiselect[0].set_value([]).run()
    assert not at.exception
    assert len(at.warning) >= 1

    # Resetar e filtrar para um subgrupo real com 1 registro -> correlação exibe N/A
    at.sidebar.button[0].click().run()
    at.sidebar.radio[0].set_value("Visualização gráfica").run()
    at.sidebar.multiselect[0].set_value(["male"]).run()
    at.sidebar.multiselect[1].set_value(["group A"]).run()
    at.sidebar.multiselect[2].set_value(["master's degree"]).run()
    at.sidebar.multiselect[3].set_value(["free/reduced"]).run()
    at.sidebar.multiselect[4].set_value(["none"]).run()
    assert not at.exception
    assert len(at.warning) >= 1
    assert (at.dataframe[0].value == "N/A").all().all()





