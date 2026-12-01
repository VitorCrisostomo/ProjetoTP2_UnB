# Backend

API Flask + SQLite do sistema de ocorrências (TP2/UnB). Requer **Python 3.14**;
o SQLite já vem com o Python.

## Instalação

Na pasta `backend`:

```powershell
# Windows (PowerShell)
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

```bash
# Linux ou macOS
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Se o PowerShell bloquear a ativação, use `.\.venv\Scripts\python.exe` no lugar
de `python`.

## Iniciar a API

No Windows, `.\iniciar-backend.ps1` define uma chave de desenvolvimento e sobe o
servidor. Em outros sistemas:

```bash
export TP2_SECRET_KEY=desenvolvimento-local
python -m flask --app app run --debug
```

A API responde em `http://127.0.0.1:5000` (`/health` devolve `{"status": "ok"}`).
O banco `instance/tp2.sqlite3` é criado a partir de `app/schema.sql` na
inicialização, sem apagar dados. `tipos-exemplo.sql` e `regiao-exemplo.sql`
têm dados de exemplo para testes manuais.

Conta de moderação (o papel `administrador` também modera):

```bash
python -m flask --app app criar-moderador          # cria uma conta nova
python -m flask --app app definir-papel EMAIL administrador   # promove uma existente
```

## Estrutura

```text
app/
  __init__.py      fábrica create_app, blueprints e tratamento de erros
  schema.sql       todas as tabelas
  db.py            conexão SQLite e comando init-db
  erros.py         exceções de negócio com status HTTP (400, 401, 403, 404, 409, 422)
  requisicao.py    corpo JSON, confirmação e controle de acesso (exigir_conta...)
  <dominio>/       conta, tipo, regiao, ocorrencia, voto, acompanhamento,
                   notificacao, preferencia, estatistica
    <dominio>_model.py       dataclasses
    <dominio>_repository.py  SQL
    <dominio>_service.py     regras de negócio (lançam exceções de app.erros)
    <dominio>_route.py       endpoints HTTP
tests/             testes de API por historieta
docs/source/       documentação Sphinx
```

Regras do padrão:

- A rota só lê a requisição, chama `exigir_*` e o serviço, e devolve JSON.
- O serviço valida e lança `DadosInvalidosError`, `NaoEncontradoError` etc.;
  a fábrica converte qualquer `ErroApi` em `{"erro": mensagem}` com o status dela.
- Consultas sem regra (listar tipos, regiões, contas) podem ir direto ao repositório.
- Operações destrutivas exigem `{"confirmar": true}` (`exigir_confirmacao`).

## Verificações

```bash
python -m ruff check .
python -m ruff format --check .
python -m mypy .
python -m pytest            # cobertura mínima de 80%
python -m sphinx -b html -n -W --keep-going docs/source docs/build/html
```

Para um teste só, sem cobertura: `python -m pytest tests/test_tipo_route.py --no-cov`.
Use `python -m ruff format .` para formatar. A documentação gerada fica em
`docs/build/html/index.html`.
