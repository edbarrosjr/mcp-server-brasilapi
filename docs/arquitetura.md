# Arquitetura

```
cliente MCP (Claude Desktop, Claude Code, ...)
        │  stdio / streamable-http
        ▼
server.py ── build_server() registra as tools
        │
tools/*.py ── uma tool por módulo, descrição pensada para o modelo
        │
client.py ── BrasilAPIClient (httpx), validação e erros padronizados
        ▼
https://brasilapi.com.br/api
```

## Decisões

- **Uma tool por módulo** com função `register(server, client)`: facilita testar e revisar.
- **Cliente injetável**: os testes usam `httpx.MockTransport`, sem rede.
- **Annotations** (`readOnlyHint`, `openWorldHint`) em todas as tools, porque nenhuma altera estado.
- **Erros legíveis**: `BrasilAPIError` vira uma mensagem de erro clara para o modelo.
