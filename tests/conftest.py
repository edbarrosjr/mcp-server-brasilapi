"""Fixtures: um servidor ligado a uma BrasilAPI simulada, acessado por um cliente MCP real."""

from __future__ import annotations

import logging

import httpx
import pytest
from mcp import Client

from mcp_server_brasilapi.client import BrasilAPIClient
from mcp_server_brasilapi.server import build_server

RESPOSTAS = {
    "/api/cep/v2/01001000": {
        "cep": "01001000",
        "state": "SP",
        "city": "São Paulo",
        "neighborhood": "Sé",
        "street": "Praça da Sé",
        "service": "open-cep",
    },
    "/api/cnpj/v1/00000000000191": {
        "cnpj": "00000000000191",
        "razao_social": "BANCO DO BRASIL SA",
        "nome_fantasia": "",
        "descricao_situacao_cadastral": "ATIVA",
        "data_inicio_atividade": "1966-08-01",
        "cnae_fiscal_descricao": "Bancos múltiplos, com carteira comercial",
        "porte": "DEMAIS",
        "capital_social": 120000000000,
        "municipio": "BRASILIA",
        "uf": "DF",
        "cep": "70040912",
        "qsa": [{"nome_socio": "FULANO DE TAL", "qualificacao_socio": "Presidente"}],
        "campo_que_nao_usamos": 123,
    },
    "/api/feriados/v1/2026": [
        {"date": "2026-01-01", "name": "Confraternização mundial", "type": "national"},
        {"date": "2026-12-25", "name": "Natal", "type": "national"},
    ],
    "/api/banks/v1/1": {
        "ispb": "00000000",
        "name": "BCO DO BRASIL S.A.",
        "code": 1,
        "fullName": "Banco do Brasil S.A.",
    },
    "/api/banks/v1/500": {"inesperado": True},
}


def api_simulada(request: httpx.Request) -> httpx.Response:
    path = request.url.path
    if path in RESPOSTAS:
        return httpx.Response(200, json=RESPOSTAS[path])
    if path.endswith("/banks/v1/429"):
        return httpx.Response(429)
    if path.endswith("/banks/v1/503"):
        return httpx.Response(503)
    return httpx.Response(404, json={"message": "não encontrado"})


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture
def brasilapi() -> BrasilAPIClient:
    http = httpx.AsyncClient(
        base_url="https://brasilapi.test/api", transport=httpx.MockTransport(api_simulada)
    )
    return BrasilAPIClient(http=http)


@pytest.fixture
async def mcp(brasilapi: BrasilAPIClient, caplog: pytest.LogCaptureFixture):
    # Erros de tool são esperados em vários testes; silencia o log do SDK.
    caplog.set_level(logging.CRITICAL)
    async with Client(build_server(brasilapi)) as client:
        yield client
