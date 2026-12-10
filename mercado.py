import yfinance as yf
import requests
import xml.etree.ElementTree as ET
from urllib.parse import quote
from datetime import date, timedelta


def buscar_preco_acao(ticker):
    ticker = ticker.strip().upper().replace(".SA", "")
    historico = yf.Ticker(ticker + ".SA").history(period="1mo")

    if historico.empty:
        return {"erro": f"Não encontrei dados para {ticker}."}

    preco_inicio = float(historico["Close"].iloc[0])
    preco_atual = float(historico["Close"].iloc[-1])
    variacao = (preco_atual - preco_inicio) / preco_inicio * 100

    return {
        "ticker": ticker,
        "preco_atual": round(preco_atual, 2),
        "variacao_mes_pct": round(variacao, 2),
    }


def buscar_cdi(dias=30):
    fim = date.today()
    inicio = fim - timedelta(days=dias)
    url = (
        "https://api.bcb.gov.br/dados/serie/bcdata.sgs.12/dados"
        f"?formato=json&dataInicial={inicio:%d/%m/%Y}&dataFinal={fim:%d/%m/%Y}"
    )
    dados = requests.get(url, timeout=10).json()

    acumulado = 1
    for dia in dados:
        acumulado *= 1 + float(dia["valor"]) / 100

    return {"cdi_mes_pct": round((acumulado - 1) * 100, 2)}


def buscar_inflacao():
    url = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.433/dados/ultimos/1?formato=json"
    dados = requests.get(url, timeout=10).json()

    return {
        "ipca_pct": float(dados[0]["valor"]),
        "mes_referencia": dados[0]["data"][3:],
    }


def buscar_noticias(ticker, quantidade=5):
    busca = quote(f"{ticker} ações")
    url = f"https://news.google.com/rss/search?q={busca}&hl=pt-BR&gl=BR&ceid=BR:pt-419"
    raiz = ET.fromstring(requests.get(url, timeout=10).content)

    noticias = []
    for item in raiz.findall(".//item")[:quantidade]:
        noticias.append({
            "titulo": item.find("title").text,
            "link": item.find("link").text,
        })
    return noticias

def buscar_variacao_dia(ticker):
    ticker = ticker.strip().upper().replace(".SA", "")
    historico = yf.Ticker(ticker + ".SA").history(period="5d")

    if len(historico) < 2:
        return {"ticker": ticker, "erro": "Sem dados no momento"}

    anterior = float(historico["Close"].iloc[-2])
    atual = float(historico["Close"].iloc[-1])
    variacao = (atual - anterior) / anterior * 100

    return {
        "ticker": ticker,
        "preco_atual": round(atual, 2),
        "variacao_dia_pct": round(variacao, 2),
    }

def buscar_noticias_mercado(tema="mercado financeiro bolsa", quantidade=10):
    busca = quote(tema)
    url = f"https://news.google.com/rss/search?q={busca}&hl=pt-BR&gl=BR&ceid=BR:pt-419"
    raiz = ET.fromstring(requests.get(url, timeout=10).content)

    noticias = []
    for item in raiz.findall(".//item")[:quantidade]:
        titulo_completo = item.find("title").text
        fonte = item.find("source")
        noticias.append({
            "titulo": titulo_completo.rsplit(" - ", 1)[0],
            "fonte": fonte.text if fonte is not None else "",
            "link": item.find("link").text,
            "data": item.find("pubDate").text,
        })
    return noticias

def buscar_variacao_simbolo(simbolo):
    historico = yf.Ticker(simbolo).history(period="5d")
    if len(historico) < 2:
        return {"erro": "Sem dados no momento"}

    anterior = float(historico["Close"].iloc[-2])
    atual = float(historico["Close"].iloc[-1])
    return {
        "valor": round(atual, 2),
        "variacao_dia_pct": round((atual - anterior) / anterior * 100, 2),
    }


def buscar_indicadores():
    return {
        "ibovespa": buscar_variacao_simbolo("^BVSP"),
        "dolar": buscar_variacao_simbolo("BRL=X"),
        "cdi": buscar_cdi(),
        "inflacao": buscar_inflacao(),
    }

    PERIODOS_VALIDOS = {"1mo", "3mo", "6mo", "1y"}


def buscar_historico(ticker, periodo="1mo"):
    ticker = ticker.strip().upper().replace(".SA", "")
    PERIODOS_VALIDOS = {"1mo", "3mo", "6mo", "1y"}


def buscar_historico(ticker, periodo="1mo"):

    historico = yf.Ticker(ticker + ".SA").history(period=periodo)
    if historico.empty:
        return {"ticker": ticker, "erro": f"Não encontrei dados para {ticker}."}

    return {
        "ticker": ticker,
        "periodo": periodo,
        "datas": [d.strftime("%Y-%m-%d") for d in historico.index],
        "precos": [round(float(p), 2) for p in historico["Close"]],
    }

if __name__ == "__main__":
    print(buscar_preco_acao("VALE3"))
    print(buscar_cdi())
    print(buscar_inflacao())
    print(buscar_noticias("VALE3"))