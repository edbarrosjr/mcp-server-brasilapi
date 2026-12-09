"""Ponto de entrada do servidor MCP."""

from __future__ import annotations

import argparse

from mcp.server import MCPServer

from . import __version__, prompts, resources
from .client import BrasilAPIClient
from .tools import bancos, cep, cnpj, feriados

INSTRUCTIONS = (
    "Consulta dados públicos brasileiros pela BrasilAPI: endereço por CEP, cadastro de empresa "
    "por CNPJ, feriados nacionais por ano e banco por código de compensação. Todas as tools "
    "são somente leitura. Erros voltam com uma mensagem que explica o que corrigir."
)


def build_server(client: BrasilAPIClient | None = None) -> MCPServer:
    client = client or BrasilAPIClient()
    server = MCPServer("brasilapi", instructions=INSTRUCTIONS, version=__version__)
    for modulo in (cep, cnpj, feriados, bancos):
        modulo.register(server, client)
    resources.register(server)
    prompts.register(server)
    return server


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="mcp-server-brasilapi", description=INSTRUCTIONS)
    parser.add_argument(
        "--transport",
        choices=["stdio", "streamable-http"],
        default="stdio",
        help="stdio para clientes locais (padrão); streamable-http para acesso remoto.",
    )
    parser.add_argument("--version", action="version", version=__version__)
    args = parser.parse_args(argv)
    build_server().run(transport=args.transport)


if __name__ == "__main__":
    main()
