"""Sobe o servidor como subprocesso, do jeito que um cliente MCP local faz."""

import sys

from mcp import Client, StdioServerParameters


async def test_servidor_responde_via_stdio():
    params = StdioServerParameters(
        command=sys.executable, args=["-m", "mcp_server_brasilapi.server"]
    )
    async with Client(params) as client:
        tools = (await client.list_tools()).tools
        assert len(tools) == 4
        # Erro de validação local: prova a ida e volta sem depender de rede.
        r = await client.call_tool("consultar_cep", {"cep": "123"})
        assert r.is_error
