# ProjetoTP2 UnB

Sistema de registro e acompanhamento de ocorrências para Técnicas de
Programação 2 da Universidade de Brasília.

## Desenvolvimento do backend

Consulte o [guia de desenvolvimento do backend](backend/README.md) para instalar
Python 3.14, criar o ambiente virtual, baixar as dependências e executar testes,
cobertura, análise estática e documentação.

O backend é uma API Flask com banco SQLite. No Windows, inicie com
`backend/iniciar-backend.ps1` (veja [Iniciar a API](backend/README.md#iniciar-a-api)).

## Desenvolvimento do frontend

Consulte o [guia de desenvolvimento do frontend](frontend/README.md) para instalar
Node.js e as dependências, iniciar o Next.js e executar testes, cobertura,
formatação, análise estática, verificação de tipos e documentação TypeDoc.

O frontend é uma aplicação Next.js que consome a API e mostra as ocorrências
em lista e no mapa do Google Maps.

Repositório oficial: [VitorCrisostomo/ProjetoTP2_UnB](https://github.com/VitorCrisostomo/ProjetoTP2_UnB).
