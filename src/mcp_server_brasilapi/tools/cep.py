from __future__ import annotations

from typing import Annotated

from mcp.server import MCPServer
from pydantic import Field

from ..client import BrasilAPIClient
from ..models import Endereco
from . import SOMENTE_LEITURA, executar


def register(server: MCPServer, client: BrasilAPIClient) -> None:
    @server.tool(
        name="consultar_cep",
        title="Consultar CEP",
        description=(
            "Busca o endereço (logradouro, bairro, cidade e UF) de um CEP brasileiro. "
            "Use quando tiver um CEP e precisar do endereço. Não faz a busca inversa: "
            "não encontra o CEP a partir de um nome de rua."
        ),
        annotations=SOMENTE_LEITURA,
    )
    async def consultar_cep(
        cep: Annotated[str, Field(description="CEP com 8 dígitos, com ou sem hífen.")],
    ) -> Endereco:
        return await executar(client.cep(cep))
