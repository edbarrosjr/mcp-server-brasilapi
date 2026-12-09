from __future__ import annotations

from typing import Annotated

from mcp.server import MCPServer
from pydantic import Field

from ..client import BrasilAPIClient
from ..models import Banco
from . import SOMENTE_LEITURA, executar


def register(server: MCPServer, client: BrasilAPIClient) -> None:
    @server.tool(
        name="consultar_banco",
        title="Consultar banco",
        description=(
            "Busca um banco brasileiro pelo código de compensação (os 3 dígitos usados em "
            "transferências, como 1 para Banco do Brasil ou 341 para Itaú) e devolve nome e ISPB. "
            "Use para identificar o banco de uma conta. Não busca por nome."
        ),
        annotations=SOMENTE_LEITURA,
    )
    async def consultar_banco(
        codigo: Annotated[int, Field(description="Código de compensação, de 0 a 999.")],
    ) -> Banco:
        return await executar(client.banco(codigo))
