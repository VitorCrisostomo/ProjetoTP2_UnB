"""Operações de persistência das ocorrências."""

import sqlite3

from app.ocorrencia.ocorrencia_model import Ocorrencia


def buscar_ocorrencia_por_id(
    conexao: sqlite3.Connection,
    ocorrencia_id: int,
) -> Ocorrencia | None:
    """Busca uma ocorrência pelo identificador."""

    registro = conexao.execute(
        """
        SELECT o.id, o.autor_id, o.autor_nome, o.tipo_id,
               t.nome AS tipo, o.descricao,
               o.latitude, o.longitude, o.criada_em,
                (
                    SELECT COUNT(*)
                    FROM votos v
                    WHERE v.ocorrencia_id = o.id) AS total_votos
        FROM ocorrencias o
        JOIN tipos_ocorrencia t ON t.id = o.tipo_id
        WHERE o.id = ?
        """,
        (ocorrencia_id,),
    ).fetchone()

    if registro is None:
        return None

    return Ocorrencia(
        id=registro["id"],
        autor_id=registro["autor_id"],
        tipo_id=registro["tipo_id"],
        tipo=registro["tipo"],
        descricao=registro["descricao"],
        latitude=registro["latitude"],
        longitude=registro["longitude"],
        criada_em=registro["criada_em"],
        total_votos=registro["total_votos"],
        autor_nome=registro["autor_nome"],
    )


def inserir_ocorrencia(
    conexao: sqlite3.Connection,
    autor_id: int,
    tipo_id: int,
    descricao: str,
    latitude: float,
    longitude: float,
    criada_em: str,
    *,
    autor_nome: str,
) -> Ocorrencia:
    """Insere uma ocorrência e devolve o registro completo."""

    cursor = conexao.execute(
        """
        INSERT INTO ocorrencias (
            autor_id,
            tipo_id,
            descricao,
            latitude,
            longitude,
            criada_em,
            autor_nome
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            autor_id,
            tipo_id,
            descricao,
            latitude,
            longitude,
            criada_em,
            autor_nome,
        ),
    )

    conexao.commit()

    assert cursor.lastrowid is not None

    ocorrencia = buscar_ocorrencia_por_id(
        conexao,
        cursor.lastrowid,
    )

    assert ocorrencia is not None

    return ocorrencia


def alterar_ocorrencia(
    conexao: sqlite3.Connection,
    ocorrencia_id: int,
    tipo_id: int,
    descricao: str,
) -> Ocorrencia:
    """Atualiza o tipo e a descrição de uma ocorrência."""

    conexao.execute(
        """
        UPDATE ocorrencias
        SET tipo_id = ?, descricao = ?
        WHERE id = ?
        """,
        (tipo_id, descricao, ocorrencia_id),
    )

    conexao.commit()

    ocorrencia = buscar_ocorrencia_por_id(
        conexao,
        ocorrencia_id,
    )

    assert ocorrencia is not None
    return ocorrencia


def remover_ocorrencia(
    conexao: sqlite3.Connection,
    ocorrencia_id: int,
) -> None:
    """Remove definitivamente uma ocorrência."""

    conexao.execute(
        "DELETE FROM ocorrencias WHERE id = ?",
        (ocorrencia_id,),
    )

    conexao.commit()


def listar_ocorrencias(
    conexao: sqlite3.Connection,
    tipos_ids: list[int] | None = None,
    acompanhadas_por: int | None = None,
) -> list[Ocorrencia]:
    """Lista as mais recentes primeiro, filtrando por tipos ou por acompanhamento."""

    filtros: list[str] = []
    parametros: list[int] = []

    if tipos_ids:
        marcadores = ", ".join("?" for _ in tipos_ids)
        filtros.append(f"o.tipo_id IN ({marcadores})")
        parametros += tipos_ids

    if acompanhadas_por is not None:
        filtros.append(
            "o.id IN (SELECT ocorrencia_id FROM acompanhamentos WHERE conta_id = ?)"
        )
        parametros.append(acompanhadas_por)

    filtro = f"WHERE {' AND '.join(filtros)}" if filtros else ""

    registros = conexao.execute(
        f"""
        SELECT o.id, o.autor_id, o.autor_nome, o.tipo_id,
               t.nome AS tipo, o.descricao,
               o.latitude, o.longitude, o.criada_em,
                (
                    SELECT COUNT(*)
                    FROM votos v
                    WHERE v.ocorrencia_id = o.id
                ) AS total_votos
        FROM ocorrencias o
        JOIN tipos_ocorrencia t ON t.id = o.tipo_id
        {filtro}
        ORDER BY o.id DESC
        """,
        parametros,
    ).fetchall()

    return [
        Ocorrencia(
            id=registro["id"],
            autor_id=registro["autor_id"],
            tipo_id=registro["tipo_id"],
            tipo=registro["tipo"],
            descricao=registro["descricao"],
            latitude=registro["latitude"],
            longitude=registro["longitude"],
            criada_em=registro["criada_em"],
            total_votos=registro["total_votos"],
            autor_nome=registro["autor_nome"],
        )
        for registro in registros
    ]
