"""Validação local de entradas, para falhar cedo e com mensagem clara antes de chamar a API."""

from __future__ import annotations

import re


def normalizar_cep(cep: str) -> str:
    digitos = re.sub(r"\D", "", cep)
    if len(digitos) != 8:
        raise ValueError("CEP deve ter 8 dígitos, por exemplo 01001-000.")
    return digitos


def _dv_cnpj(base: str) -> int:
    # Pesos 2..9 da direita para a esquerda. O valor de cada caractere é ord(c) - 48,
    # regra que cobre tanto o CNPJ numérico quanto o alfanumérico.
    pesos = [2, 3, 4, 5, 6, 7, 8, 9]
    soma = sum((ord(c) - 48) * pesos[i % 8] for i, c in enumerate(reversed(base)))
    resto = soma % 11
    return 0 if resto < 2 else 11 - resto


def normalizar_cnpj(cnpj: str) -> str:
    limpo = re.sub(r"[.\-/\s]", "", cnpj).upper()
    if not re.fullmatch(r"[0-9A-Z]{12}\d{2}", limpo):
        raise ValueError("CNPJ deve ter 14 caracteres, por exemplo 00.000.000/0001-91.")
    if len(set(limpo)) == 1:
        raise ValueError("CNPJ inválido.")
    dv1 = _dv_cnpj(limpo[:12])
    dv2 = _dv_cnpj(limpo[:12] + str(dv1))
    if limpo[12:] != f"{dv1}{dv2}":
        raise ValueError("CNPJ inválido: dígitos verificadores não conferem.")
    return limpo


def validar_ano(ano: int) -> int:
    if not 1900 <= ano <= 2199:
        raise ValueError("Ano deve estar entre 1900 e 2199.")
    return ano


def validar_codigo_banco(codigo: int) -> int:
    if not 0 <= codigo <= 999:
        raise ValueError("Código de compensação deve estar entre 0 e 999.")
    return codigo
