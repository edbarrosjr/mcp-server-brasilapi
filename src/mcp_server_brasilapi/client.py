"""Cliente HTTP fino para a BrasilAPI (https://brasilapi.com.br)."""

from __future__ import annotations

from typing import Any

import httpx

BASE_URL = "https://brasilapi.com.br/api"


class BrasilAPIError(RuntimeError):
    """Erro retornado pela BrasilAPI ou pela camada de transporte."""


class BrasilAPIClient:
    def __init__(self, http: httpx.AsyncClient | None = None, base_url: str = BASE_URL) -> None:
        self._http = http or httpx.AsyncClient(base_url=base_url, timeout=10.0)

    async def get(self, path: str) -> Any:
        try:
            response = await self._http.get(path)
        except httpx.HTTPError as exc:  # rede, timeout etc.
            raise BrasilAPIError(f"Falha ao chamar a BrasilAPI: {exc}") from exc
        if response.status_code == 404:
            raise BrasilAPIError("Recurso não encontrado na BrasilAPI.")
        if response.is_error:
            raise BrasilAPIError(f"BrasilAPI respondeu {response.status_code}.")
        return response.json()

    async def cep(self, cep: str) -> dict[str, Any]:
        digits = "".join(ch for ch in cep if ch.isdigit())
        if len(digits) != 8:
            raise ValueError("CEP deve ter 8 dígitos.")
        return await self.get(f"/cep/v2/{digits}")
