"""Resources: dados de referência estáveis, que o cliente pode anexar ao contexto."""

from __future__ import annotations

import json

from mcp.server import MCPServer

UFS = {
    "AC": "Acre", "AL": "Alagoas", "AP": "Amapá", "AM": "Amazonas", "BA": "Bahia",
    "CE": "Ceará", "DF": "Distrito Federal", "ES": "Espírito Santo", "GO": "Goiás",
    "MA": "Maranhão", "MT": "Mato Grosso", "MS": "Mato Grosso do Sul", "MG": "Minas Gerais",
    "PA": "Pará", "PB": "Paraíba", "PR": "Paraná", "PE": "Pernambuco", "PI": "Piauí",
    "RJ": "Rio de Janeiro", "RN": "Rio Grande do Norte", "RS": "Rio Grande do Sul",
    "RO": "Rondônia", "RR": "Roraima", "SC": "Santa Catarina", "SP": "São Paulo",
    "SE": "Sergipe", "TO": "Tocantins",
}  # fmt: skip


def register(server: MCPServer) -> None:
    @server.resource(
        "brasilapi://ufs",
        name="ufs",
        title="Unidades federativas",
        description="Siglas e nomes dos 26 estados brasileiros e do Distrito Federal.",
        mime_type="application/json",
    )
    def ufs() -> str:
        return json.dumps(UFS, ensure_ascii=False)
