"""Ferramentas MCP. Cada módulo registra suas tools em `register(server, client)`."""

from __future__ import annotations

from collections.abc import Awaitable
from typing import TypeVar

from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from ..client import BrasilAPIError

T = TypeVar("T")

# Todas as tools só leem dados públicos de um serviço externo.
SOMENTE_LEITURA = ToolAnnotations(
    readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True
)


async def executar(chamada: Awaitable[T]) -> T:
    """Converte erros esperados em ToolError, com mensagem que o modelo consegue usar."""
    try:
        return await chamada
    except ValueError as exc:
        raise ToolError(f"Entrada inválida: {exc}") from exc
    except BrasilAPIError as exc:
        raise ToolError(str(exc)) from exc
