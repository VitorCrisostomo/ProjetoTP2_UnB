"""Operações de persistência das preferências de notificação."""

import json
import sqlite3

from app.preferencia.preferencia_model import Preferencia


def criar_tabela_preferencias(conexao: sqlite3.Connection) -> None:
    """Cria a tabela de preferências, caso ela ainda não exista."""

    conexao.execute(
        """
        CREATE TABLE IF NOT EXISTS preferencias_notificacao (
            conta_id INTEGER PRIMARY KEY,
            regiao_id INTEGER NOT NULL,
            tipos_ids TEXT NOT NULL,
            FOREIGN KEY (conta_id)
                REFERENCES contas(id) ON DELETE CASCADE,
            FOREIGN KEY (regiao_id)
                REFERENCES regioes(id)
        )
        """
    )
    conexao.commit()


def salvar_preferencia(
    conexao: sqlite3.Connection,
    conta_id: int,
    tipos_ids: list[int],
    regiao_id: int,
) -> None:
    """Grava a preferência de notificação de uma conta."""

    conexao.execute(
        """
        INSERT OR REPLACE INTO preferencias_notificacao (conta_id, regiao_id, tipos_ids)
        VALUES (?, ?, ?)
        """,
        (conta_id, regiao_id, json.dumps(tipos_ids)),
    )
    conexao.commit()


def _para_preferencia(registro: sqlite3.Row) -> Preferencia:
    """Converte uma linha da tabela em um objeto Preferencia."""

    return Preferencia(
        conta_id=registro["conta_id"],
        tipos_ids=tuple(json.loads(registro["tipos_ids"])),
        regiao_id=registro["regiao_id"],
    )


def buscar_preferencia(
    conexao: sqlite3.Connection,
    conta_id: int,
) -> Preferencia | None:
    """Busca a preferência de notificação de uma conta."""

    registro = conexao.execute(
        """
        SELECT conta_id, regiao_id, tipos_ids
        FROM preferencias_notificacao
        WHERE conta_id = ?
        """,
        (conta_id,),
    ).fetchone()

    if registro is None:
        return None

    return _para_preferencia(registro)


def remover_preferencia(
    conexao: sqlite3.Connection,
    conta_id: int,
) -> bool:
    """Remove a preferência da conta e informa se ela existia."""

    cursor = conexao.execute(
        "DELETE FROM preferencias_notificacao WHERE conta_id = ?",
        (conta_id,),
    )
    conexao.commit()
    return cursor.rowcount == 1


def listar_preferencias(conexao: sqlite3.Connection) -> list[Preferencia]:
    """Lista as preferências de notificação de todas as contas."""

    registros = conexao.execute(
        """
        SELECT conta_id, regiao_id, tipos_ids
        FROM preferencias_notificacao
        ORDER BY conta_id
        """
    ).fetchall()

    return [_para_preferencia(registro) for registro in registros]
