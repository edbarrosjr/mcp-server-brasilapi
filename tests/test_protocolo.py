"""Testes pelo protocolo: um cliente MCP em memória fala com o servidor de verdade."""

import json

TOOLS = {"consultar_cep", "consultar_cnpj", "listar_feriados", "consultar_banco"}


def texto(resultado) -> str:
    return "".join(bloco.text for bloco in resultado.content if bloco.type == "text")


async def test_servidor_se_apresenta(mcp):
    assert mcp.server_info.name == "brasilapi"
    assert mcp.server_info.version
    assert "BrasilAPI" in mcp.instructions


async def test_tools_tem_contrato_completo(mcp):
    tools = {t.name: t for t in (await mcp.list_tools()).tools}
    assert set(tools) == TOOLS
    for tool in tools.values():
        assert tool.title
        assert len(tool.description) > 80, "a descrição precisa dizer quando usar a tool"
        assert tool.annotations.read_only_hint is True
        assert tool.annotations.destructive_hint is False
        assert tool.output_schema, "toda tool declara o schema de saída"
        for nome, prop in tool.input_schema["properties"].items():
            assert prop.get("description"), f"{tool.name}.{nome} sem descrição"


async def test_consultar_cep(mcp):
    r = await mcp.call_tool("consultar_cep", {"cep": "01001-000"})
    assert not r.is_error
    assert r.structured_content == {
        "cep": "01001000",
        "uf": "SP",
        "cidade": "São Paulo",
        "bairro": "Sé",
        "logradouro": "Praça da Sé",
    }
    # O mesmo conteúdo vai como texto, para clientes sem suporte a saída estruturada.
    assert json.loads(texto(r)) == r.structured_content


async def test_consultar_cnpj(mcp):
    r = await mcp.call_tool("consultar_cnpj", {"cnpj": "00.000.000/0001-91"})
    assert not r.is_error
    empresa = r.structured_content
    assert empresa["razao_social"] == "BANCO DO BRASIL SA"
    assert empresa["situacao_cadastral"] == "ATIVA"
    assert empresa["nome_fantasia"] is None, "string vazia vira None"
    assert empresa["socios"] == [{"nome": "FULANO DE TAL", "qualificacao": "Presidente"}]
    assert "campo_que_nao_usamos" not in empresa


async def test_listar_feriados(mcp):
    r = await mcp.call_tool("listar_feriados", {"ano": 2026})
    assert not r.is_error
    assert r.structured_content["ano"] == 2026
    assert [f["data"] for f in r.structured_content["feriados"]] == ["2026-01-01", "2026-12-25"]


async def test_consultar_banco(mcp):
    r = await mcp.call_tool("consultar_banco", {"codigo": 1})
    assert not r.is_error
    assert r.structured_content["nome_completo"] == "Banco do Brasil S.A."
    assert r.structured_content["ispb"] == "00000000"


async def test_entrada_invalida_vira_erro_legivel(mcp):
    r = await mcp.call_tool("consultar_cnpj", {"cnpj": "00.000.000/0001-92"})
    assert r.is_error
    assert "dígitos verificadores" in texto(r)


async def test_nao_encontrado(mcp):
    r = await mcp.call_tool("consultar_cep", {"cep": "99999999"})
    assert r.is_error
    assert "CEP 99999999 não encontrado" in texto(r)


async def test_erros_da_api(mcp):
    limite = await mcp.call_tool("consultar_banco", {"codigo": 429})
    assert limite.is_error and "Limite de requisições" in texto(limite)
    fora = await mcp.call_tool("consultar_banco", {"codigo": 503})
    assert fora.is_error and "erro 503" in texto(fora)
    estranho = await mcp.call_tool("consultar_banco", {"codigo": 500})
    assert estranho.is_error and "formato inesperado" in texto(estranho)


async def test_resource_ufs(mcp):
    recursos = (await mcp.list_resources()).resources
    assert [str(r.uri) for r in recursos] == ["brasilapi://ufs"]
    conteudo = (await mcp.read_resource("brasilapi://ufs")).contents[0]
    ufs = json.loads(conteudo.text)
    assert len(ufs) == 27
    assert ufs["SP"] == "São Paulo"


async def test_prompt_conferir_cadastro(mcp):
    assert [p.name for p in (await mcp.list_prompts()).prompts] == ["conferir_cadastro"]
    prompt = await mcp.get_prompt(
        "conferir_cadastro", {"cnpj": "00.000.000/0001-91", "cep": "70040-912"}
    )
    mensagem = prompt.messages[0].content.text
    assert "00.000.000/0001-91" in mensagem and "70040-912" in mensagem
    assert "consultar_cnpj" in mensagem and "consultar_cep" in mensagem
