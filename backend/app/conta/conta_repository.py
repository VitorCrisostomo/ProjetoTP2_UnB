"""Persistência das contas."""

import sqlite3

from app.conta.conta_model import Conta

_COLUNAS = "id, nome, email, senha_hash, papel, restrita"


def _para_conta(registro: sqlite3.Row) -> Conta:
    return Conta(**{**dict(registro), "restrita": bool(registro["restrita"])})


def _buscar(conexao: sqlite3.Connection, campo: str, valor: object) -> Conta | None:
    registro = conexao.execute(
        f"SELECT {_COLUNAS} FROM contas WHERE {campo} = ?", (valor,)
    ).fetchone()
    return None if registro is None else _para_conta(registro)


def inserir_conta(
    conexao: sqlite3.Connection, nome: str, email: str, senha_hash: str, papel: str
) -> Conta | None:
    """Insere a conta; devolve None se o e-mail já estiver cadastrado."""

    with conexao:
        cursor = conexao.execute(
            "INSERT INTO contas (nome, email, senha_hash, papel) VALUES (?, ?, ?, ?) "
            "ON CONFLICT(email) DO NOTHING",
            (nome, email, senha_hash, papel),
        )
    if cursor.rowcount == 0 or cursor.lastrowid is None:
        return None
    return Conta(cursor.lastrowid, nome, email, senha_hash, papel)


def buscar_conta_por_id(conexao: sqlite3.Connection, conta_id: int) -> Conta | None:
    """Busca uma conta pelo identificador."""

    return _buscar(conexao, "id", conta_id)


def buscar_conta_por_email(conexao: sqlite3.Connection, email: str) -> Conta | None:
    """Busca uma conta pelo e-mail."""

    return _buscar(conexao, "email", email)


def listar_contas(conexao: sqlite3.Connection) -> list[Conta]:
    """Lista todas as contas em ordem alfabética."""

    registros = conexao.execute(f"SELECT {_COLUNAS} FROM contas ORDER BY nome, id")
    return [_para_conta(registro) for registro in registros]


def atualizar_campos(
    conexao: sqlite3.Connection, conta_id: int, **campos: object
) -> None:
    """Atualiza as colunas informadas (nomes fixos definidos pelo serviço)."""

    atribuicoes = ", ".join(f"{coluna} = ?" for coluna in campos)
    with conexao:
        conexao.execute(
            f"UPDATE contas SET {atribuicoes} WHERE id = ?",
            (*campos.values(), conta_id),
        )


def remover_conta(conexao: sqlite3.Connection, conta_id: int) -> None:
    """Remove a conta (votos, acompanhamentos e avisos dela vão junto)."""

    with conexao:
        conexao.execute("DELETE FROM contas WHERE id = ?", (conta_id,))
