import httpx
import pytest

from mcp_server_brasilapi.client import BrasilAPIClient, BrasilAPIError
from mcp_server_brasilapi.server import build_server


def fake_client(handler) -> BrasilAPIClient:
    http = httpx.AsyncClient(
        base_url="https://brasilapi.test/api", transport=httpx.MockTransport(handler)
    )
    return BrasilAPIClient(http=http)


async def test_lista_tools():
    server = build_server(fake_client(lambda r: httpx.Response(200, json={})))
    names = [t.name for t in await server.list_tools()]
    assert "consultar_cep" in names


async def test_cep_normaliza_digitos():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["path"] = request.url.path
        return httpx.Response(200, json={"cep": "01001000", "state": "SP"})

    data = await fake_client(handler).cep("01001-000")
    assert seen["path"].endswith("/cep/v2/01001000")
    assert data["state"] == "SP"


async def test_cep_invalido():
    with pytest.raises(ValueError):
        await fake_client(lambda r: httpx.Response(200)).cep("123")


async def test_cep_nao_encontrado():
    with pytest.raises(BrasilAPIError):
        await fake_client(lambda r: httpx.Response(404)).cep("99999999")
