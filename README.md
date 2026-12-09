# mcp-server-brasilapi

[![CI](https://github.com/edbarrosjr/mcp-server-brasilapi/actions/workflows/ci.yml/badge.svg)](https://github.com/edbarrosjr/mcp-server-brasilapi/actions/workflows/ci.yml)
[![Licença: MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-blue.svg)](LICENSE)

Servidor [MCP (Model Context Protocol)](https://modelcontextprotocol.io) que dá a agentes como o Claude acesso a dados públicos brasileiros pela [BrasilAPI](https://brasilapi.com.br): CEP, CNPJ, feriados nacionais e bancos.

> Parte de um portfólio executável sobre construção de agentes com Claude. Este repositório mostra como estruturar um servidor MCP: tools com descrições pensadas para o modelo, saída estruturada, erros acionáveis e testes pelo protocolo.

## O que o servidor expõe

### Tools

| Tool | Entrada | Devolve |
| --- | --- | --- |
| `consultar_cep` | `cep` | Logradouro, bairro, cidade e UF |
| `consultar_cnpj` | `cnpj` | Razão social, situação cadastral, atividade, endereço e sócios |
| `listar_feriados` | `ano` | Feriados nacionais do ano |
| `consultar_banco` | `codigo` | Nome e ISPB do banco |

Todas são somente leitura, declaram schema de saída e validam a entrada antes de chamar a API (inclusive o dígito verificador do CNPJ, no formato numérico e no alfanumérico).

### Resource

- `brasilapi://ufs`: siglas e nomes das 27 unidades federativas.

### Prompt

- `conferir_cadastro(cnpj, cep)`: confere se a empresa está ativa e se o CEP informado bate com o cadastro.

## Instalação

```bash
git clone https://github.com/edbarrosjr/mcp-server-brasilapi
cd mcp-server-brasilapi
python -m venv .venv && source .venv/bin/activate
pip install -e .
```

## Uso

### Claude Code

```bash
claude mcp add brasilapi -- /caminho/para/.venv/bin/mcp-server-brasilapi
```

### Claude Desktop

Em `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "brasilapi": {
      "command": "/caminho/para/.venv/bin/mcp-server-brasilapi"
    }
  }
}
```

### HTTP

```bash
mcp-server-brasilapi --transport streamable-http
```

### Exemplo

> **Você:** A empresa de CNPJ 00.000.000/0001-91 está ativa? E 25/12/2026 cai em feriado?
>
> O modelo chama `consultar_cnpj` e `listar_feriados` e responde com a situação cadastral e a data.

Quando algo dá errado, o modelo recebe uma frase que diz o que fazer:

```
Entrada inválida: CNPJ inválido: dígitos verificadores não conferem.
```

## Estrutura

```
src/mcp_server_brasilapi/
├── server.py        # build_server() e CLI
├── tools/           # uma tool por módulo
├── resources.py     # brasilapi://ufs
├── prompts.py       # conferir_cadastro
├── client.py        # cliente HTTP da BrasilAPI
├── validators.py    # CEP, CNPJ, ano, código de banco
└── models.py        # modelos de saída
tests/
├── test_protocolo.py   # cliente MCP em memória contra o servidor
├── test_stdio.py       # servidor como subprocesso
├── test_validators.py
└── integracao/         # contrato com a API real (opcional)
docs/arquitetura.md     # decisões de design
```

As decisões de design estão em [docs/arquitetura.md](docs/arquitetura.md).

## Desenvolvimento

```bash
pip install -e ".[dev]"
ruff check . && ruff format --check .
pytest -q                  # sem rede
pytest -q -m integracao    # contra a BrasilAPI real
```

Para inspecionar o servidor na interface do MCP Inspector:

```bash
npx @modelcontextprotocol/inspector mcp-server-brasilapi
```

### Adicionar uma tool

1. Crie o método no `BrasilAPIClient` e o modelo de saída em `models.py`.
2. Crie `tools/<nome>.py` com `register(server, client)`, seguindo `tools/cep.py`.
3. Registre o módulo em `server.py`.
4. Acrescente a resposta simulada em `tests/conftest.py` e um teste em `tests/test_protocolo.py`.

## Limitações

- Depende da disponibilidade e dos limites de uso da BrasilAPI, um serviço comunitário.
- Feriados estaduais e municipais não são cobertos.
- Os dados de CNPJ refletem a base pública da Receita Federal usada pela BrasilAPI, que pode ter atraso.

## Licença

[MIT](LICENSE)
