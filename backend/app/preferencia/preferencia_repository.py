"""Operações de persistência das preferências de notificação."""

import json
import sqlite3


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
        INSERT INTO preferencias_notificacao (conta_id, regiao_id, tipos_ids)
        VALUES (?, ?, ?)
        """,
        (conta_id, regiao_id, json.dumps(tipos_ids)),
    )
    conexao.commit()
