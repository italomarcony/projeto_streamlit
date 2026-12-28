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


def test_carregar_dados_valida_esquema_base_bruta():
    df = app_module.carregar_dados(DATASET_PATH)

    assert df.shape == (1000, 8)
    assert list(df.columns) == EXPECTED_COLUMNS


def test_aplicar_filtros_combina_criterios_e_trata_amostra_vazia():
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


