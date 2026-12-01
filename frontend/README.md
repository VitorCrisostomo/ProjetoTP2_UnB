# Frontend

Interface Next.js (App Router) do sistema de ocorrências (TP2/UnB). Requer
**Node.js 26.x** e **npm 12.x** (`.nvmrc` registra a versão de referência).

| Especificação    | Ferramenta                                     |
| ---------------- | ---------------------------------------------- |
| Linguagem        | TypeScript estrito e Next.js 16 (`src/app/`)   |
| Padrão de código | ESLint com TypeScript-ESLint e Prettier        |
| Testes           | Vitest, Testing Library e jsdom (`tests/`)     |
| Cobertura        | `@vitest/coverage-v8`, mínimo de 80% em `src/` |
| Documentação     | TypeDoc (`typedoc.json`, saída em `docs/api/`) |

## Instalação e execução

Na pasta `frontend`:

```text
npm ci
npm run dev
```

Abra [localhost:3000](http://localhost:3000). No PowerShell, se `npm.ps1` for
bloqueado, use `npm.cmd`. Inicie o [backend](../backend/README.md) antes: o
endereço padrão é `http://127.0.0.1:5000` e pode ser trocado com `BACKEND_URL`.

O mapa precisa de `frontend/.env.local` (veja `.env.example`) com
`NEXT_PUBLIC_GOOGLE_MAPS_API_KEY`. No Google Cloud, habilite a **Maps
JavaScript API** e restrinja a chave ao endereço local. Sem a chave, `/mapa`
mostra uma orientação no lugar do mapa.

O Next.js guarda o cookie de sessão do Flask (`HttpOnly`) e consulta
`GET /conta` para saber quem está logado. A sessão vale 15 minutos a partir do
login. Mantenha a mesma `TP2_SECRET_KEY` no backend entre reinícios.

## Estrutura

```text
src/
  app/                  rotas (uma pasta por página), layout e globals.css
  components/           ActionDialog (diálogo de confirmação) e PageTabs
  lib/
    api.ts              getJson, getList, send e sessão; fala com o Flask
    types.ts            tipos das respostas da API
    format.ts           datas e coordenadas
    form.ts             leitura de campos de FormData
  features/<área>/      conta, ocorrencias, mapa, estatisticas, administracao
    data.ts             leituras usadas pelas páginas (Server Components)
    actions.ts          Server Actions ("use server") que alteram dados
    components/         componentes de cliente da área
tests/                  um arquivo por página ou componente; helpers.ts
```

Regras do padrão:

- Páginas são Server Components: carregam dados com `data.ts` e passam aos
  componentes. Nenhum componente de cliente chama `fetch` direto.
- Toda alteração passa por `send()` em uma Server Action. Em caso de sucesso,
  `send()` revalida as páginas; o erro volta como `{ error }`.
- Toda ação que altera dados abre um `ActionDialog`.
- Estilos ficam só em `globals.css`, com classes genéricas (`card`, `list`,
  `actions`, `form`, `dialog`, `primary`, `danger`...).
- Importe de `src/` com `@/`.

## Verificações

| Comando                | O que faz                                      |
| ---------------------- | ---------------------------------------------- |
| `npm run lint`         | ESLint, sem erros nem avisos                   |
| `npm run format:check` | Confere a formatação (`npm run format` aplica) |
| `npm run typecheck`    | Gera os tipos das rotas e roda `tsc --noEmit`  |
| `npm test`             | Testes com cobertura (`coverage/index.html`)   |
| `npm run test:watch`   | Testes em modo interativo, para TDD            |
| `npm run docs`         | TypeDoc; avisos fazem o comando falhar         |
| `npm run build`        | Build de produção (`npm start` a executa)      |
| `npm run check`        | Todas as verificações acima, em sequência      |

Para um arquivo de teste só: `npx vitest run tests/auth.test.ts`.

## Dependências

Use `npm ci` para instalar e `npm install --save-exact pacote@versao` só para
mudar dependências; depois rode `npm run check` e versione `package.json` e
`package-lock.json`. O `npm audit` aponta um aviso moderado em `minimatch`
(dependência do TypeDoc) que ainda não tem correção compatível.
