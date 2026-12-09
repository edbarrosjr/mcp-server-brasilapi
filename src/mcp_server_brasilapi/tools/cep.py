"""Tool de exemplo: consulta de CEP. Serve de modelo para as próximas tools."""

from __future__ import annotations

from typing import Any

from mcp.server import MCPServer
from mcp.types import ToolAnnotations

from ..client import BrasilAPIClient


def register(server: MCPServer, client: BrasilAPIClient) -> None:
    @server.tool(
        name="consultar_cep",
        description=(
            "Busca o endereço (logradouro, bairro, cidade, UF) de um CEP brasileiro. "
            "Use quando o usuário informar um CEP com 8 dígitos, com ou sem hífen."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True),
    )
    async def consultar_cep(cep: str) -> dict[str, Any]:
        return await client.cep(cep)
