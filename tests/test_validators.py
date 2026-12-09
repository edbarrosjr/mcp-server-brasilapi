import pytest

from mcp_server_brasilapi.validators import (
    normalizar_cep,
    normalizar_cnpj,
    validar_ano,
    validar_codigo_banco,
)


@pytest.mark.parametrize("entrada", ["01001000", "01001-000", " 01.001-000 "])
def test_cep_valido(entrada):
    assert normalizar_cep(entrada) == "01001000"


@pytest.mark.parametrize("entrada", ["", "123", "010010001", "abcdefgh"])
def test_cep_invalido(entrada):
    with pytest.raises(ValueError):
        normalizar_cep(entrada)


@pytest.mark.parametrize(
    ("entrada", "esperado"),
    [
        ("00.000.000/0001-91", "00000000000191"),
        ("00000000000191", "00000000000191"),
        # CNPJ alfanumérico (formato válido a partir de julho de 2026).
        ("12.ABC.345/01DE-35", "12ABC34501DE35"),
        ("12abc34501de35", "12ABC34501DE35"),
    ],
)
def test_cnpj_valido(entrada, esperado):
    assert normalizar_cnpj(entrada) == esperado


@pytest.mark.parametrize(
    "entrada",
    ["", "123", "00000000000192", "11111111111111", "12ABC34501DE36", "0000000000019X"],
)
def test_cnpj_invalido(entrada):
    with pytest.raises(ValueError):
        normalizar_cnpj(entrada)


def test_ano_e_banco():
    assert validar_ano(2026) == 2026
    assert validar_codigo_banco(341) == 341
    for invalido in (1899, 2200):
        with pytest.raises(ValueError):
            validar_ano(invalido)
    for invalido in (-1, 1000):
        with pytest.raises(ValueError):
            validar_codigo_banco(invalido)
