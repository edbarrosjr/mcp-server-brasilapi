"""Prompts: fluxos prontos que o usuário pode acionar no cliente MCP."""

from __future__ import annotations

from mcp.server import MCPServer


def register(server: MCPServer) -> None:
    @server.prompt(
        name="conferir_cadastro",
        title="Conferir cadastro de empresa",
        description="Confere se um CNPJ está ativo e se o CEP informado bate com o cadastro.",
    )
    def conferir_cadastro(cnpj: str, cep: str) -> str:
        return (
            f"Confira o cadastro da empresa de CNPJ {cnpj}, que informou o CEP {cep}.\n\n"
            "1. Use consultar_cnpj para obter a situação cadastral e o endereço registrado.\n"
            "2. Use consultar_cep para obter o endereço do CEP informado.\n"
            "3. Compare cidade e UF dos dois resultados.\n\n"
            "Responda com: situação cadastral, se o endereço confere ou não, e qualquer "
            "divergência encontrada. Se uma consulta falhar, diga qual e por quê, sem supor "
            "o resultado."
        )
