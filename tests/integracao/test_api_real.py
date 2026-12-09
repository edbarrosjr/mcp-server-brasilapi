"""Testes contra a BrasilAPI real. Não rodam por padrão: `pytest -m integracao`."""

import pytest

from mcp_server_brasilapi.client import BrasilAPIClient

pytestmark = pytest.mark.integracao


async def test_contrato_da_api_real():
    client = BrasilAPIClient()
    try:
        endereco = await client.cep("01001-000")
        assert endereco.uf == "SP"

        empresa = await client.cnpj("00.000.000/0001-91")
        assert "BANCO DO BRASIL" in empresa.razao_social.upper()

        feriados = await client.feriados(2026)
        assert any(f.data == "2026-12-25" for f in feriados.feriados)

        banco = await client.banco(1)
        assert banco.ispb == "00000000"
    finally:
        await client.aclose()
