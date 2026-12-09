"""Modelos de saída das tools.

A BrasilAPI devolve dezenas de campos em algumas rotas. As tools expõem só o que é útil
para um agente, com nomes em português e tipos estáveis. O schema de saída de cada tool
é gerado a partir destes modelos; a conversão a partir da resposta da API fica em `da_api`.
"""

from __future__ import annotations

from typing import Any, Self

from pydantic import BaseModel, Field


def _texto(valor: Any) -> str | None:
    """Normaliza strings vazias para None."""
    if valor is None:
        return None
    texto = str(valor).strip()
    return texto or None


class Endereco(BaseModel):
    cep: str
    uf: str
    cidade: str
    bairro: str | None = None
    logradouro: str | None = None

    @classmethod
    def da_api(cls, d: dict[str, Any]) -> Self:
        return cls(
            cep=d["cep"],
            uf=d["state"],
            cidade=d["city"],
            bairro=_texto(d.get("neighborhood")),
            logradouro=_texto(d.get("street")),
        )


class Socio(BaseModel):
    nome: str
    qualificacao: str | None = None


class Empresa(BaseModel):
    cnpj: str
    razao_social: str
    nome_fantasia: str | None = None
    situacao_cadastral: str | None = Field(
        default=None, description="Por exemplo ATIVA, BAIXADA, INAPTA ou SUSPENSA."
    )
    data_inicio_atividade: str | None = None
    atividade_principal: str | None = None
    natureza_juridica: str | None = None
    porte: str | None = None
    capital_social: float | None = None
    logradouro: str | None = None
    numero: str | None = None
    bairro: str | None = None
    municipio: str | None = None
    uf: str | None = None
    cep: str | None = None
    socios: list[Socio] = Field(default_factory=list)

    @classmethod
    def da_api(cls, d: dict[str, Any]) -> Self:
        socios = [
            Socio(nome=s["nome_socio"], qualificacao=_texto(s.get("qualificacao_socio")))
            for s in d.get("qsa") or []
            if s.get("nome_socio")
        ]
        return cls(
            cnpj=str(d["cnpj"]),
            razao_social=d["razao_social"],
            nome_fantasia=_texto(d.get("nome_fantasia")),
            situacao_cadastral=_texto(d.get("descricao_situacao_cadastral")),
            data_inicio_atividade=_texto(d.get("data_inicio_atividade")),
            atividade_principal=_texto(d.get("cnae_fiscal_descricao")),
            natureza_juridica=_texto(d.get("natureza_juridica")),
            porte=_texto(d.get("porte")),
            capital_social=d.get("capital_social"),
            logradouro=_texto(d.get("logradouro")),
            numero=_texto(d.get("numero")),
            bairro=_texto(d.get("bairro")),
            municipio=_texto(d.get("municipio")),
            uf=_texto(d.get("uf")),
            cep=_texto(d.get("cep")),
            socios=socios,
        )


class Feriado(BaseModel):
    data: str = Field(description="Data no formato AAAA-MM-DD.")
    nome: str
    tipo: str | None = None


class Feriados(BaseModel):
    ano: int
    feriados: list[Feriado]

    @classmethod
    def da_api(cls, ano: int, itens: list[dict[str, Any]]) -> Self:
        return cls(
            ano=ano,
            feriados=[
                Feriado(data=i["date"], nome=i["name"], tipo=_texto(i.get("type"))) for i in itens
            ],
        )


class Banco(BaseModel):
    codigo: int | None = None
    ispb: str
    nome: str
    nome_completo: str | None = None

    @classmethod
    def da_api(cls, d: dict[str, Any]) -> Self:
        return cls(
            codigo=d.get("code"),
            ispb=str(d["ispb"]),
            nome=d["name"],
            nome_completo=_texto(d.get("fullName")),
        )
