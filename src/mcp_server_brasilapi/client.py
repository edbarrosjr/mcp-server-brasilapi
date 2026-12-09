"""Cliente HTTP fino para a BrasilAPI (https://brasilapi.com.br)."""

from __future__ import annotations

from typing import Any

import httpx

from . import __version__
from .models import Banco, Empresa, Endereco, Feriados
from .validators import normalizar_cep, normalizar_cnpj, validar_ano, validar_codigo_banco

BASE_URL = "https://brasilapi.com.br/api"


class BrasilAPIError(RuntimeError):
    """Erro retornado pela BrasilAPI ou pela camada de transporte."""


class NaoEncontrado(BrasilAPIError):
    """A BrasilAPI respondeu 404 para o recurso pedido."""


class BrasilAPIClient:
    def __init__(self, http: httpx.AsyncClient | None = None, base_url: str = BASE_URL) -> None:
        self._http = http or httpx.AsyncClient(
            base_url=base_url,
            timeout=httpx.Timeout(10.0, connect=5.0),
            headers={"User-Agent": f"mcp-server-brasilapi/{__version__}"},
            # Repete só falhas de conexão; respostas de erro não são repetidas.
            transport=httpx.AsyncHTTPTransport(retries=2),
        )

    async def aclose(self) -> None:
        await self._http.aclose()

    async def _get(self, path: str, o_que: str) -> Any:
        try:
            response = await self._http.get(path)
        except httpx.TimeoutException as exc:
            raise BrasilAPIError("A BrasilAPI demorou demais para responder.") from exc
        except httpx.HTTPError as exc:
            raise BrasilAPIError(f"Falha de rede ao chamar a BrasilAPI: {exc}") from exc
        if response.status_code in (400, 404):
            raise NaoEncontrado(f"{o_que} não encontrado na BrasilAPI.")
        if response.status_code == 429:
            raise BrasilAPIError("Limite de requisições da BrasilAPI atingido. Tente mais tarde.")
        if response.is_error:
            raise BrasilAPIError(f"BrasilAPI respondeu com erro {response.status_code}.")
        try:
            return response.json()
        except ValueError as exc:
            raise BrasilAPIError("A BrasilAPI devolveu uma resposta que não é JSON.") from exc

    @staticmethod
    def _converter(conversao: Any, *args: Any) -> Any:
        try:
            return conversao(*args)
        except (KeyError, TypeError, ValueError) as exc:
            raise BrasilAPIError(
                "A BrasilAPI devolveu uma resposta em formato inesperado."
            ) from exc

    async def cep(self, cep: str) -> Endereco:
        digitos = normalizar_cep(cep)
        return self._converter(
            Endereco.da_api, await self._get(f"/cep/v2/{digitos}", f"CEP {digitos}")
        )

    async def cnpj(self, cnpj: str) -> Empresa:
        limpo = normalizar_cnpj(cnpj)
        return self._converter(
            Empresa.da_api, await self._get(f"/cnpj/v1/{limpo}", f"CNPJ {limpo}")
        )

    async def feriados(self, ano: int) -> Feriados:
        validar_ano(ano)
        dados = await self._get(f"/feriados/v1/{ano}", f"Calendário de {ano}")
        return self._converter(Feriados.da_api, ano, dados)

    async def banco(self, codigo: int) -> Banco:
        validar_codigo_banco(codigo)
        return self._converter(
            Banco.da_api, await self._get(f"/banks/v1/{codigo}", f"Banco {codigo}")
        )
