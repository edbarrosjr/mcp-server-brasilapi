# Arquitetura

```
cliente MCP (Claude Desktop, Claude Code, ...)
        │  stdio ou streamable-http
        ▼
server.py      build_server() monta o servidor e registra tudo
        │
tools/*.py     uma tool por módulo: nome, descrição, schema de entrada e de saída
resources.py   dados de referência (UFs)
prompts.py     fluxos prontos (conferir cadastro)
        │
client.py      BrasilAPIClient: HTTP, timeouts, erros padronizados
validators.py  validação local (CEP, CNPJ com dígito verificador)
models.py      modelos de saída enxutos, em português
        ▼
https://brasilapi.com.br/api
```

## Decisões de design

### Descrições escritas para o modelo

A descrição é o que o modelo lê para decidir qual tool chamar. Cada uma diz o que a tool devolve, quando usar e o que ela **não** faz ("não faz busca inversa", "não consulta CPF", "não inclui feriados municipais"). Os limites evitam chamadas erradas entre tools parecidas.

### Saída estruturada e enxuta

A rota de CNPJ da BrasilAPI devolve dezenas de campos. A tool devolve cerca de quinze, com nomes estáveis em português. Menos tokens no contexto e um `outputSchema` que o cliente pode validar. A conversão fica em `da_api` de cada modelo, então o schema publicado é exatamente o do modelo.

### Erros que o modelo consegue corrigir

Há três tipos de falha, e todas voltam como resultado de tool com `isError: true` e uma frase clara:

| Situação | Mensagem |
| --- | --- |
| Entrada inválida (validada localmente, sem gastar chamada) | "Entrada inválida: CNPJ inválido: dígitos verificadores não conferem." |
| Recurso não existe | "CEP 99999999 não encontrado na BrasilAPI." |
| Falha do serviço (timeout, 429, 5xx, formato inesperado) | "Limite de requisições da BrasilAPI atingido. Tente mais tarde." |

Assim o modelo distingue "corrija a entrada" de "tente depois" de "não existe", em vez de receber um stack trace.

### Annotations

Todas as tools declaram `readOnlyHint`, `idempotentHint` e `openWorldHint`, e `destructiveHint: false`. O cliente pode liberar a execução sem pedir confirmação.

### Tool, resource ou prompt

- **Tool**: precisa de parâmetro e chama um serviço externo (CEP, CNPJ, feriados, banco).
- **Resource**: dado estável que o cliente anexa ao contexto sem chamada do modelo (lista de UFs).
- **Prompt**: fluxo que o usuário aciona de propósito (conferir cadastro combina duas tools).

### Testável sem rede

`build_server(client)` recebe o cliente HTTP por injeção. Os testes usam `httpx.MockTransport` e um **cliente MCP em memória**, então exercitam o protocolo de verdade (listagem, schemas, chamada, erro) em milissegundos. Um teste sobe o servidor por stdio como subprocesso. O contrato com a API real fica em `tests/integracao`, fora do caminho crítico do CI.
