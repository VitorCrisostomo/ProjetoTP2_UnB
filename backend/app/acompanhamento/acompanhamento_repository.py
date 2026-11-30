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


def listar_ids_acompanhados(
    conexao: sqlite3.Connection,
    conta_id: int,
) -> list[int]:
    """Lista os identificadores das ocorrências acompanhadas pela conta."""

    registros = conexao.execute(
        """
        SELECT ocorrencia_id
        FROM acompanhamentos
        WHERE conta_id = ?
        ORDER BY ocorrencia_id DESC
        """,
        (conta_id,),
    ).fetchall()

    return [int(registro["ocorrencia_id"]) for registro in registros]


def listar_acompanhantes(
    conexao: sqlite3.Connection,
    ocorrencia_id: int,
) -> list[int]:
    """Lista as contas que acompanham a ocorrência."""

    registros = conexao.execute(
        "SELECT conta_id FROM acompanhamentos WHERE ocorrencia_id = ?",
        (ocorrencia_id,),
    ).fetchall()

    return [int(registro["conta_id"]) for registro in registros]
