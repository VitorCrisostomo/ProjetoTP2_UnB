"""Persistência das notificações."""

import sqlite3

from app.notificacao.notificacao_model import Notificacao


def inserir_notificacoes(
    conexao: sqlite3.Connection,
    contas_ids: list[int],
    tipo: str,
    ocorrencia_id: int,
    mensagem: str,
    criada_em: str,
) -> None:
    """Grava o mesmo aviso na caixa de cada conta."""

    with conexao:
        conexao.executemany(
            "INSERT INTO notificacoes (conta_id, tipo, ocorrencia_id, mensagem, "
            "criada_em) VALUES (?, ?, ?, ?, ?)",
            [(conta, tipo, ocorrencia_id, mensagem, criada_em) for conta in contas_ids],
        )


def listar_notificacoes(
    conexao: sqlite3.Connection, conta_id: int
) -> list[Notificacao]:
    """Avisos da conta, do mais recente ao mais antigo."""

    registros = conexao.execute(
        "SELECT id, tipo, ocorrencia_id, mensagem, criada_em FROM notificacoes "
        "WHERE conta_id = ? ORDER BY id DESC",
        (conta_id,),
    )
    return [Notificacao(**dict(registro)) for registro in registros]


def remover_notificacoes(
    conexao: sqlite3.Connection, conta_id: int, ate_id: int
) -> None:
    """Apaga os avisos da conta até o identificador informado."""

    with conexao:
        conexao.execute(
            "DELETE FROM notificacoes WHERE conta_id = ? AND id <= ?",
            (conta_id, ate_id),
        )
