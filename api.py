import time
from typing import List, Literal
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from agente import perguntar, gerar_resumo_do_dia
from mercado import buscar_variacao_dia, buscar_noticias_mercado, buscar_indicadores, buscar_historico
from pathlib import Path
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Aurum API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

ACOES_DESTAQUE = {
    "PETR4": "Petrobras",
    "VALE3": "Vale",
    "ITUB4": "Itaú",
    "BBDC4": "Bradesco",
    "BBAS3": "Banco do Brasil",
    "MGLU3": "Magazine Luiza",
}


# ===== CACHE =====
cache = {}


def com_cache(chave, segundos, funcao):
    agora = time.time()
    guardado = cache.get(chave)
    if guardado and agora - guardado["hora"] < segundos:
        return guardado["dados"]

    dados = funcao()
    # Só guarda se veio tudo certo (se teve erro, tenta de novo na próxima)
    if "erro" not in str(dados):
        cache[chave] = {"dados": dados, "hora": agora}
    return dados


def calcular_destaques():
    resultado = []
    for ticker, nome in ACOES_DESTAQUE.items():
        dados = buscar_variacao_dia(ticker)
        dados["nome"] = nome
        resultado.append(dados)
    return resultado


def calcular_noticias():
    return buscar_noticias_mercado(quantidade=10)


def calcular_resumo():
    indicadores = com_cache("indicadores", 300, buscar_indicadores)
    acoes = com_cache("destaques", 300, calcular_destaques)
    manchetes = [n["titulo"] for n in com_cache("noticias", 600, calcular_noticias)[:5]]
    return gerar_resumo_do_dia(indicadores, acoes, manchetes)


# ===== ROTAS =====
class Mensagem(BaseModel):
    # Só aceita "user" ou "assistant": ninguém consegue mandar "system"
    # e trocar as instruções da IA (proteção contra prompt injection)
    role: Literal["user", "assistant"]
    content: str


class Pergunta(BaseModel):
    texto: str
    historico: List[Mensagem] = []


@app.get("/status")
def inicio():
    return {"status": "Aurum API funcionando"}


@app.post("/perguntar")
def fazer_pergunta(pergunta: Pergunta):
    historico = [m.model_dump() for m in pergunta.historico]
    return {"resposta": perguntar(pergunta.texto, historico)}


@app.get("/destaques")
def destaques():
    return com_cache("destaques", 300, calcular_destaques)


@app.get("/indicadores")
def indicadores():
    return com_cache("indicadores", 300, buscar_indicadores)


@app.get("/noticias")
def noticias(quantidade: int = 10):
    return com_cache("noticias", 600, calcular_noticias)[:quantidade]


@app.get("/resumo")
def resumo():
    return {"resumo": com_cache("resumo", 1800, calcular_resumo)}


@app.get("/historico/{ticker}")
def historico(ticker: str, periodo: str = "1mo"):
    chave = f"historico-{ticker.upper()}-{periodo}"
    return com_cache(chave, 600, lambda: buscar_historico(ticker, periodo))



# ===== SITE =====
# Fica por último: as rotas da API acima têm prioridade
PASTA_SITE = Path(__file__).parent / "site"
app.mount("/", StaticFiles(directory=PASTA_SITE, html=True), name="site")
