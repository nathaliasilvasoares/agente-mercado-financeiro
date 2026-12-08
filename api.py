from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from agente import perguntar
from mercado import buscar_variacao_dia

ACOES_DESTAQUE = {
    "PETR4": "Petrobras",
    "VALE3": "Vale",
    "ITUB4": "Itaú",
    "BBDC4": "Bradesco",
    "BBAS3": "Banco do Brasil",
    "MGLU3": "Magazine Luiza",
}
app = FastAPI(title="Agente de Mercado")

# Permite que o site (frontend) converse com a API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class Pergunta(BaseModel):
    texto: str


@app.get("/")
def inicio():
    return {"status": "Agente de Mercado funcionando 📈"}


@app.post("/perguntar")
def fazer_pergunta(pergunta: Pergunta):
    return {"resposta": perguntar(pergunta.texto)}
@app.get("/destaques")
def destaques():
    resultado = []
    for ticker, nome in ACOES_DESTAQUE.items():
        dados = buscar_variacao_dia(ticker)
        dados["nome"] = nome
        resultado.append(dados)
    return resultado