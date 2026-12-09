from __future__ import annotations

from typing import Annotated

from mcp.server import MCPServer
from pydantic import Field

from ..client import BrasilAPIClient
from ..models import Feriados
from . import SOMENTE_LEITURA, executar


def register(server: MCPServer, client: BrasilAPIClient) -> None:
    @server.tool(
        name="listar_feriados",
        title="Listar feriados nacionais",
        description=(
            "Lista os feriados nacionais do Brasil em um ano, com data (AAAA-MM-DD) e nome. "
            "Use para saber se uma data é feriado ou planejar prazos em dias úteis. "
            "Não inclui feriados estaduais nem municipais."
        ),
        annotations=SOMENTE_LEITURA,
    )
    async def listar_feriados(
        ano: Annotated[int, Field(description="Ano com 4 dígitos, por exemplo 2026.")],
    ) -> Feriados:
        return await executar(client.feriados(ano))
