# Aurum 🪙

Agente de IA que explica o mercado financeiro para quem nunca investiu.
🔗 **Acesse o site:** https://aurum-uq4q.onrender.com/

> O site está no plano gratuito do Render: o primeiro acesso pode levar cerca de 50 segundos para carregar.

O Aurum mostra cotações, notícias e comparações com CDI e inflação, sempre explicando
em linguagem simples o que cada número significa. Ele é **informativo**: não recomenda
investimentos.

## Como ele é

![Página inicial do Aurum](prints/inicio.png)

![Chat com IA do Aurum](prints/chat.png)

## O que ele faz
- Busca o preço de ações e mostra a variação
- Compara o rendimento com CDI e inflação (IPCA)
- Junta notícias do mercado com o preço das ações
- Responde dúvidas no chat, como "o que é CDI?" ou "essa alta é boa ou ruim?"
- Lembra da conversa e guarda o histórico de chats, como o ChatGPT

## Tecnologias
- **Python**: lógica do agente e funções de mercado
- **Groq (LLM)**: a IA que conversa com o usuário
- **FastAPI**: API que liga o agente ao site
- **HTML, CSS e JavaScript**: site próprio (azul-marinho e dourado)

## Estrutura
- `mercado.py`: funções de preço, CDI, IPCA e notícias
- `agente.py`: o agente de IA que usa essas funções
- `api.py`: a API em FastAPI
- `site/`: o front-end

## Autora
Nathalia da Silva Soares · [LinkedIn](https://www.linkedin.com/in/nathaliasilvasoares)
