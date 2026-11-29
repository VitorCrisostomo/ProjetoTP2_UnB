"""Operações de persistência dos acompanhamentos de ocorrências."""

import sqlite3


def criar_tabela_acompanhamentos(conexao: sqlite3.Connection) -> None:
    """Cria a tabela de acompanhamentos, caso ela ainda não exista."""

    conexao.execute(
        """
        CREATE TABLE IF NOT EXISTS acompanhamentos (
            ocorrencia_id INTEGER NOT NULL,
            conta_id INTEGER NOT NULL,
            PRIMARY KEY (ocorrencia_id, conta_id),
            FOREIGN KEY (ocorrencia_id)
                REFERENCES ocorrencias(id) ON DELETE CASCADE,
            FOREIGN KEY (conta_id)
                REFERENCES contas(id) ON DELETE CASCADE
        )
        """
    )
    conexao.commit()


def inserir_acompanhamento(
    conexao: sqlite3.Connection,
    ocorrencia_id: int,
    conta_id: int,
) -> bool:
    """Persiste o acompanhamento e informa se ele foi inserido."""

    cursor = conexao.execute(
        """
        INSERT INTO acompanhamentos (ocorrencia_id, conta_id)
        VALUES (?, ?)
        ON CONFLICT (ocorrencia_id, conta_id) DO NOTHING
        """,
        (ocorrencia_id, conta_id),
    )
    conexao.commit()
    return cursor.rowcount == 1


def remover_acompanhamento(
    conexao: sqlite3.Connection,
    ocorrencia_id: int,
    conta_id: int,
) -> bool:
    """Remove o acompanhamento e informa se ele existia."""

    cursor = conexao.execute(
        """
        DELETE FROM acompanhamentos
        WHERE ocorrencia_id = ? AND conta_id = ?
        """,
        (ocorrencia_id, conta_id),
    )
    conexao.commit()
    return cursor.rowcount == 1
