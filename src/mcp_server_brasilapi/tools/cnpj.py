from __future__ import annotations

from typing import Annotated

from mcp.server import MCPServer
from pydantic import Field

from ..client import BrasilAPIClient
from ..models import Empresa
from . import SOMENTE_LEITURA, executar


def register(server: MCPServer, client: BrasilAPIClient) -> None:
    @server.tool(
        name="consultar_cnpj",
        title="Consultar CNPJ",
        description=(
            "Busca os dados cadastrais públicos de uma empresa pelo CNPJ: razão social, "
            "nome fantasia, situação cadastral, atividade principal, endereço e sócios. "
            "Use para conferir se uma empresa existe e está ativa. Não consulta CPF."
        ),
        annotations=SOMENTE_LEITURA,
    )
    async def consultar_cnpj(
        cnpj: Annotated[str, Field(description="CNPJ com 14 caracteres, com ou sem pontuação.")],
    ) -> Empresa:
        return await executar(client.cnpj(cnpj))
