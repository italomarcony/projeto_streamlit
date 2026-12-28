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

