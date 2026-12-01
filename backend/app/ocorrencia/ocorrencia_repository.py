"""Persistência das ocorrências."""

import sqlite3

from app.ocorrencia.ocorrencia_model import Ocorrencia

_SELECT = """
    SELECT o.id, o.autor_id, o.autor_nome, o.tipo_id, t.nome AS tipo, o.descricao,
           o.latitude, o.longitude, o.criada_em,
           (SELECT COUNT(*) FROM votos v WHERE v.ocorrencia_id = o.id) AS total_votos
    FROM ocorrencias o JOIN tipos_ocorrencia t ON t.id = o.tipo_id
"""


def buscar_ocorrencia(
    conexao: sqlite3.Connection, ocorrencia_id: int
) -> Ocorrencia | None:
    """Busca uma ocorrência pelo identificador."""

    registro = conexao.execute(f"{_SELECT} WHERE o.id = ?", (ocorrencia_id,)).fetchone()
    return None if registro is None else Ocorrencia(**dict(registro))


def listar_ocorrencias(
    conexao: sqlite3.Connection,
    tipos_ids: list[int] | None = None,
    acompanhadas_por: int | None = None,
) -> list[Ocorrencia]:
    """Lista as mais recentes primeiro, filtrando por tipos ou por acompanhamento."""

    filtros: list[str] = []
    parametros: list[int] = []
    if tipos_ids:
        filtros.append(f"o.tipo_id IN ({', '.join('?' * len(tipos_ids))})")
        parametros += tipos_ids
    if acompanhadas_por is not None:
        filtros.append(
            "o.id IN (SELECT ocorrencia_id FROM acompanhamentos WHERE conta_id = ?)"
        )
        parametros.append(acompanhadas_por)
    onde = f"WHERE {' AND '.join(filtros)}" if filtros else ""
    registros = conexao.execute(f"{_SELECT} {onde} ORDER BY o.id DESC", parametros)
    return [Ocorrencia(**dict(registro)) for registro in registros]


def inserir_ocorrencia(
    conexao: sqlite3.Connection,
    autor_id: int,
    autor_nome: str,
    tipo_id: int,
    descricao: str,
    latitude: float,
    longitude: float,
    criada_em: str,
) -> int:
    """Insere uma ocorrência e devolve o identificador."""

    with conexao:
        cursor = conexao.execute(
            "INSERT INTO ocorrencias (autor_id, autor_nome, tipo_id, descricao, "
            "latitude, longitude, criada_em) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (autor_id, autor_nome, tipo_id, descricao, latitude, longitude, criada_em),
        )
    assert cursor.lastrowid is not None
    return cursor.lastrowid


def alterar_ocorrencia(
    conexao: sqlite3.Connection, ocorrencia_id: int, tipo_id: int, descricao: str
) -> None:
    """Atualiza o tipo e a descrição."""

    with conexao:
        conexao.execute(
            "UPDATE ocorrencias SET tipo_id = ?, descricao = ? WHERE id = ?",
            (tipo_id, descricao, ocorrencia_id),
        )


def remover_ocorrencia(conexao: sqlite3.Connection, ocorrencia_id: int) -> None:
    """Remove a ocorrência (votos e acompanhamentos vão junto)."""

    with conexao:
        conexao.execute("DELETE FROM ocorrencias WHERE id = ?", (ocorrencia_id,))
