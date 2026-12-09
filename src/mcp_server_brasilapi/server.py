"""Ponto de entrada do servidor MCP."""

from __future__ import annotations

from mcp.server import MCPServer

from .client import BrasilAPIClient
from .tools import cep


def build_server(client: BrasilAPIClient | None = None) -> MCPServer:
    client = client or BrasilAPIClient()
    server = MCPServer(
        "brasilapi",
        instructions=(
            "Consulta dados públicos brasileiros (CEP, CNPJ, feriados, bancos) via BrasilAPI."
        ),
    )
    cep.register(server, client)
    # Próximas tools: cnpj.register, feriados.register, bancos.register ...
    return server


def main() -> None:
    build_server().run(transport="stdio")


if __name__ == "__main__":
    main()
