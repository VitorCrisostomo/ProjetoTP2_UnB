"""Persistência das escolhas de tipo e região de interesse por conta."""

import sqlite3
from typing import TypedDict

from app.preferencia.preferencia_model import Preferencia


class TipoRegional(TypedDict):
    id: int
    nome: str
    habilitado: bool


class GrupoRegional(TypedDict):
    id: int
    nome: str
    tipos: list[TipoRegional]


def criar_tabela_preferencias(conexao: sqlite3.Connection) -> None:
    """Converte as listas antigas em escolhas individuais na mesma transação."""
    with conexao:
        conexao.execute("BEGIN IMMEDIATE")
        antiga = any(
            coluna[1] == "tipos_ids"
            for coluna in conexao.execute("PRAGMA table_info(preferencias_notificacao)")
        )
        if antiga:
            conexao.execute(
                "ALTER TABLE preferencias_notificacao RENAME TO preferencias_antigas"
            )
        conexao.execute("""
            CREATE TABLE IF NOT EXISTS preferencias_notificacao (
                conta_id INTEGER NOT NULL REFERENCES contas(id) ON DELETE CASCADE,
                regiao_id INTEGER NOT NULL REFERENCES regioes(id) ON DELETE CASCADE,
                tipo_id INTEGER NOT NULL
                    REFERENCES tipos_ocorrencia(id) ON DELETE CASCADE,
                PRIMARY KEY (conta_id, regiao_id, tipo_id)
            )
        """)
        if antiga:
            conexao.execute("""
                INSERT INTO preferencias_notificacao (conta_id, regiao_id, tipo_id)
                SELECT DISTINCT p.conta_id, p.regiao_id, tipo.value
                FROM preferencias_antigas p, json_each(p.tipos_ids) tipo
            """)
            conexao.execute("DROP TABLE preferencias_antigas")
        conexao.execute("""
            CREATE VIEW IF NOT EXISTS tipos_presentes_por_regiao AS
            SELECT DISTINCT r.id AS regiao_id, o.tipo_id
            FROM regioes r JOIN ocorrencias o
                ON o.latitude BETWEEN r.lat_min AND r.lat_max
                AND o.longitude BETWEEN r.lon_min AND r.lon_max
            JOIN tipos_ocorrencia t ON t.id = o.tipo_id AND t.ativo = 1
        """)


def salvar_preferencia(
    conexao: sqlite3.Connection, conta_id: int, tipos_ids: list[int], regiao_id: int
) -> None:
    """Substitui todas as escolhas pelo conjunto recebido pela API original."""
    with conexao:
        conexao.execute(
            "DELETE FROM preferencias_notificacao WHERE conta_id = ?", (conta_id,)
        )
        conexao.executemany(
            "INSERT INTO preferencias_notificacao (conta_id, regiao_id, tipo_id) "
            "VALUES (?, ?, ?)",
            [(conta_id, regiao_id, tipo) for tipo in dict.fromkeys(tipos_ids)],
        )


def buscar_preferencia(
    conexao: sqlite3.Connection, conta_id: int
) -> Preferencia | None:
    """Devolve a primeira região no formato da API original."""
    registros = conexao.execute(
        """
        SELECT regiao_id, tipo_id FROM preferencias_notificacao
        WHERE conta_id = ? AND regiao_id = (
            SELECT MIN(regiao_id) FROM preferencias_notificacao WHERE conta_id = ?
        ) ORDER BY rowid
    """,
        (conta_id, conta_id),
    ).fetchall()
    if not registros:
        return None
    return Preferencia(
        conta_id, tuple(r["tipo_id"] for r in registros), registros[0]["regiao_id"]
    )


def remover_preferencia(conexao: sqlite3.Connection, conta_id: int) -> bool:
    """Remove todas as escolhas da conta."""
    with conexao:
        cursor = conexao.execute(
            "DELETE FROM preferencias_notificacao WHERE conta_id = ?", (conta_id,)
        )
    return cursor.rowcount > 0


def listar_grupos_regionais(
    conexao: sqlite3.Connection, conta_id: int
) -> list[GrupoRegional]:
    """Inclui as escolhas já salvas para que continuem disponíveis para cancelamento."""
    registros = conexao.execute(
        """
        WITH escolhas AS (
            SELECT regiao_id, tipo_id FROM preferencias_notificacao WHERE conta_id = ?
        ), catalogo AS (
            SELECT * FROM tipos_presentes_por_regiao UNION SELECT * FROM escolhas
        )
        SELECT r.id, r.nome, t.id AS tipo_id, t.nome AS tipo,
               e.tipo_id IS NOT NULL AS habilitado
        FROM regioes r
        LEFT JOIN catalogo c ON c.regiao_id = r.id
        LEFT JOIN tipos_ocorrencia t ON t.id = c.tipo_id
        LEFT JOIN escolhas e ON e.regiao_id = r.id AND e.tipo_id = t.id
        ORDER BY r.nome COLLATE NOCASE, r.id, t.nome COLLATE NOCASE, t.id
    """,
        (conta_id,),
    )
    grupos: dict[int, GrupoRegional] = {}
    for r in registros:
        grupo = grupos.setdefault(
            r["id"], {"id": r["id"], "nome": r["nome"], "tipos": []}
        )
        if r["tipo_id"] is not None:
            grupo["tipos"].append(
                {
                    "id": r["tipo_id"],
                    "nome": r["tipo"],
                    "habilitado": bool(r["habilitado"]),
                }
            )
    return list(grupos.values())


def alterar_escolha(
    conexao: sqlite3.Connection,
    conta_id: int,
    regiao_id: int,
    tipo_id: int,
    habilitar: bool,
) -> bool:
    """Modifica apenas um par, inclusive quando há atualizações simultâneas."""
    chave = (conta_id, regiao_id, tipo_id)
    with conexao:
        if not habilitar:
            conexao.execute(
                "DELETE FROM preferencias_notificacao "
                "WHERE conta_id = ? AND regiao_id = ? AND tipo_id = ?",
                chave,
            )
            return True
        conexao.execute(
            """
            INSERT INTO preferencias_notificacao (conta_id, regiao_id, tipo_id)
            SELECT ?, regiao_id, tipo_id FROM tipos_presentes_por_regiao
            WHERE regiao_id = ? AND tipo_id = ?
            ON CONFLICT DO NOTHING
        """,
            chave,
        )
        return (
            conexao.execute(
                "SELECT 1 FROM preferencias_notificacao "
                "WHERE conta_id = ? AND regiao_id = ? AND tipo_id = ?",
                chave,
            ).fetchone()
            is not None
        )


def listar_interessados(
    conexao: sqlite3.Connection,
    tipo_id: int,
    latitude: float,
    longitude: float,
    autor_id: int,
) -> list[int]:
    """Retorna cada destinatário uma vez, inclusive em regiões sobrepostas."""
    linhas = conexao.execute(
        """
        SELECT DISTINCT p.conta_id FROM preferencias_notificacao p
        JOIN regioes r ON r.id = p.regiao_id
        WHERE p.tipo_id = ? AND ? BETWEEN r.lat_min AND r.lat_max
          AND ? BETWEEN r.lon_min AND r.lon_max AND p.conta_id != ?
    """,
        (tipo_id, latitude, longitude, autor_id),
    )
    return [r["conta_id"] for r in linhas]
