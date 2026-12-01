"""Operações de persistência das notificações."""

import sqlite3

from app.notificacao.notificacao_model import Notificacao


def inserir_notificacao(
    conexao: sqlite3.Connection,
    conta_id: int,
    tipo: str,
    ocorrencia_id: int,
    mensagem: str,
    criada_em: str,
) -> None:
    """Grava uma notificação na caixa da conta."""

    conexao.execute(
        """
        INSERT INTO notificacoes (
            conta_id, tipo, ocorrencia_id, mensagem, criada_em
        )
        VALUES (?, ?, ?, ?, ?)
        """,
        (conta_id, tipo, ocorrencia_id, mensagem, criada_em),
    )
    conexao.commit()


def listar_notificacoes(
    conexao: sqlite3.Connection,
    conta_id: int,
) -> list[Notificacao]:
    """Lista as notificações de uma conta."""

    registros = conexao.execute(
        """
        SELECT id, conta_id, tipo, ocorrencia_id, mensagem, criada_em
        FROM notificacoes
        WHERE conta_id = ?
        ORDER BY id DESC
        """,
        (conta_id,),
    ).fetchall()

    return [
        Notificacao(
            id=registro["id"],
            conta_id=registro["conta_id"],
            tipo=registro["tipo"],
            ocorrencia_id=registro["ocorrencia_id"],
            mensagem=registro["mensagem"],
            criada_em=registro["criada_em"],
        )
        for registro in registros
    ]
