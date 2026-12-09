# mcp-server-brasilapi

[![CI](https://github.com/edbarrosjr/mcp-server-brasilapi/actions/workflows/ci.yml/badge.svg)](https://github.com/edbarrosjr/mcp-server-brasilapi/actions/workflows/ci.yml)
[![Licença: MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-blue.svg)](LICENSE)

Servidor [MCP (Model Context Protocol)](https://modelcontextprotocol.io) que dá a agentes como o Claude acesso a dados públicos brasileiros pela [BrasilAPI](https://brasilapi.com.br): CEP, CNPJ, feriados nacionais e bancos.

> Parte de um portfólio executável sobre construção de agentes com Claude. Este repositório mostra como estruturar um servidor MCP: tools bem descritas, cliente desacoplado, testes sem rede e CI.

## Status

🚧 **Em construção.** A base está pronta e a primeira tool (`consultar_cep`) funciona como modelo.

## Tools

| Tool | Descrição | Status |
| --- | --- | --- |
| `consultar_cep` | Endereço a partir de um CEP | ✅ |
| `consultar_cnpj` | Dados cadastrais de um CNPJ | ⏳ |
| `listar_feriados` | Feriados nacionais de um ano | ⏳ |
| `consultar_banco` | Banco pelo código de compensação | ⏳ |

## Como rodar

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
mcp-server-brasilapi        # sobe o servidor via stdio
```

### Usar no Claude Code

```bash
claude mcp add brasilapi -- mcp-server-brasilapi
```

### Usar no Claude Desktop

```json
{
  "mcpServers": {
    "brasilapi": { "command": "mcp-server-brasilapi" }
  }
}
```

## Estrutura

```
src/mcp_server_brasilapi/
├── server.py        # build_server() e main()
├── client.py        # cliente HTTP da BrasilAPI
└── tools/           # uma tool por módulo
tests/               # testes com httpx.MockTransport (sem rede)
docs/arquitetura.md  # decisões de design
```

## Desenvolvimento

```bash
ruff check . && ruff format --check .
pytest -q
```

## Roadmap

- [ ] Tools de CNPJ, feriados e bancos
- [ ] Resources (ex.: lista de UFs) e prompts
- [ ] Transporte streamable HTTP
- [ ] Testes de integração com o MCP Inspector
- [ ] Publicação no PyPI

## Licença

[MIT](LICENSE)
