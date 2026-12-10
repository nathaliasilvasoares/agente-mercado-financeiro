import os
import json
from dotenv import load_dotenv
from groq import Groq
from mercado import buscar_preco_acao, buscar_cdi, buscar_inflacao, buscar_noticias

load_dotenv()
cliente = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODELO = "openai/gpt-oss-120b"

# Liga o nome de cada ferramenta à função Python de verdade
FUNCOES = {
    "buscar_preco_acao": buscar_preco_acao,
    "buscar_cdi": buscar_cdi,
    "buscar_inflacao": buscar_inflacao,
    "buscar_noticias": buscar_noticias,
}

# Explica pra IA o que cada ferramenta faz
FERRAMENTAS = [
    {
        "type": "function",
        "function": {
            "name": "buscar_preco_acao",
            "description": "Busca o preço atual e a variação do último mês de uma ação da bolsa brasileira (B3).",
            "parameters": {
                "type": "object",
                "properties": {
                    "ticker": {"type": "string", "description": "Código da ação, ex: PETR4, VALE3"}
                },
                "required": ["ticker"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "buscar_cdi",
            "description": "Busca quanto o CDI rendeu nos últimos 30 dias, em porcentagem.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "buscar_inflacao",
            "description": "Busca a inflação (IPCA) do último mês divulgado, em porcentagem.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "buscar_noticias",
            "description": "Busca as notícias mais recentes sobre uma ação.",
            "parameters": {
                "type": "object",
                "properties": {
                    "ticker": {"type": "string", "description": "Código da ação, ex: PETR4"}
                },
                "required": ["ticker"],
            },
        },
    },
]

INSTRUCOES = """Você é um assistente informativo sobre o mercado financeiro brasileiro, feito para iniciantes.
- Use as ferramentas para buscar dados reais. Nunca invente números.
- Explique em português, com linguagem simples.
- Quando fizer sentido, compare a ação com o CDI e a inflação.
- Se a pessoa disser o nome da empresa, descubra o código da ação.
- NUNCA recomende comprar, vender ou manter um investimento. Apenas informe e compare.

- NUNCA recomende comprar, vender ou manter um investimento. Apenas informe e compare.
- Seja breve: responda em no máximo 2 parágrafos curtos ou 5 tópicos, a menos que a pessoa peça mais detalhes."""


def perguntar(pergunta, historico=None):
    mensagens = [{"role": "system", "content": INSTRUCOES}]

    # Coloca as últimas mensagens da conversa, para a IA ter contexto
    for item in (historico or [])[-10:]:
        mensagens.append({"role": item["role"], "content": item["content"]})

    mensagens.append({"role": "user", "content": pergunta})

    for _ in range(5):
        resposta = cliente.chat.completions.create(
            model=MODELO, messages=mensagens, tools=FERRAMENTAS
        )
        msg = resposta.choices[0].message

        # Se a IA não pediu nenhuma ferramenta, é a resposta final
        if not msg.tool_calls:
            return msg.content

        # A IA pediu ferramentas: guardamos o pedido...
        mensagens.append({
            "role": "assistant",
            "content": msg.content or "",
            "tool_calls": [
                {"id": c.id, "type": "function",
                 "function": {"name": c.function.name, "arguments": c.function.arguments}}
                for c in msg.tool_calls
            ],
        })

        # ...rodamos cada função e devolvemos o resultado pra IA
        for chamada in msg.tool_calls:
            nome = chamada.function.name
            argumentos = json.loads(chamada.function.arguments or "{}")
            print(f"🔧 Usando: {nome}({argumentos})")
            resultado = FUNCOES[nome](**argumentos)
            mensagens.append({
                "role": "tool",
                "tool_call_id": chamada.id,
                "content": json.dumps(resultado, ensure_ascii=False),
            })

    return "Desculpe, não consegui responder dessa vez."

def gerar_resumo_do_dia(indicadores, acoes, noticias):
    dados = json.dumps(
        {"indicadores": indicadores, "acoes": acoes, "manchetes": noticias},
        ensure_ascii=False,
    )

    resposta = cliente.chat.completions.create(
        model=MODELO,
        messages=[
            {
                "role": "system",
                "content": (
                    "Você escreve o 'Resumo do dia' do mercado financeiro brasileiro para iniciantes. "
                    "Escreva de 3 a 4 frases curtas, em português simples, como se explicasse para um amigo. "
                    "Use só os dados recebidos, nunca invente números. "
                    "Não use emojis, títulos, listas nem negrito. "
                    "Nunca recomende comprar, vender ou manter investimentos."
                ),
            },
            {"role": "user", "content": f"Dados de hoje:\n{dados}"},
        ],
    )
    return resposta.choices[0].message.content


if __name__ == "__main__":
    print("Agente de Mercado 📈 (digite 'sair' para encerrar)\n")
    while True:
        pergunta = input("Você: ")
        if pergunta.lower() == "sair":
            break
        print("\nAgente:", perguntar(pergunta), "\n")