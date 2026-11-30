"""Operações de persistência das ocorrências."""

import sqlite3

from app.ocorrencia.ocorrencia_model import Ocorrencia


def criar_tabela_ocorrencias(
    conexao: sqlite3.Connection,
) -> None:
    """Cria a tabela de ocorrências caso ainda não exista."""

    conexao.execute(
        """
        CREATE TABLE IF NOT EXISTS ocorrencias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            autor_id INTEGER NOT NULL,
            autor_nome TEXT,
            tipo_id INTEGER NOT NULL,
            descricao TEXT NOT NULL,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            criada_em TEXT NOT NULL
        )
        """
    )

    colunas = conexao.execute("PRAGMA table_info(ocorrencias)").fetchall()
    if not any(coluna[1] == "autor_nome" for coluna in colunas):
        conexao.execute("ALTER TABLE ocorrencias ADD COLUMN autor_nome TEXT")

    conexao.execute(
        """
        UPDATE ocorrencias
        SET autor_nome = contas.nome
        FROM contas
        WHERE ocorrencias.autor_nome IS NULL AND contas.id = ocorrencias.autor_id
        """
    )
    conexao.commit()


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
) -> list[Ocorrencia]:
    """Lista ocorrências, opcionalmente filtradas por um ou mais tipos."""

    filtro = ""
    parametros: tuple[int, ...] = ()

    if tipos_ids:
        marcadores = ", ".join("?" for _ in tipos_ids)
        filtro = f"WHERE o.tipo_id IN ({marcadores})"
        parametros = tuple(tipos_ids)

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


def criar_tabela_atividades(
    conexao: sqlite3.Connection,
) -> None:
    """Cria a tabela de atividades realizadas no sistema."""

    conexao.execute(
        """
        CREATE TABLE IF NOT EXISTS atividades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conta_id INTEGER,
            tipo TEXT NOT NULL,
            criada_em TEXT NOT NULL
        )
        """
    )

    conexao.commit()


def inserir_atividade(
    conexao: sqlite3.Connection,
    conta_id: int | None,
    tipo: str,
    criada_em: str,
) -> None:
    """Registra uma atividade realizada no sistema."""

    conexao.execute(
        """
        INSERT INTO atividades (
            conta_id,
            tipo,
            criada_em
        )
        VALUES (?, ?, ?)
        """,
        (conta_id, tipo, criada_em),
    )

    conexao.commit()


def contar_pesquisas(
    conexao: sqlite3.Connection,
    inicio: str,
    fim: str,
) -> int:
    """Contabiliza pesquisas realizadas no período."""

    registro = conexao.execute(
        """
        SELECT COUNT(*)
        FROM atividades
        WHERE tipo = ?
        AND substr(criada_em, 1, 10) BETWEEN ? AND ?
        """,
        ("pesquisa", inicio, fim),
    ).fetchone()

    return int(registro[0])


def contar_usuarios_ativos(
    conexao: sqlite3.Connection,
    inicio: str,
    fim: str,
) -> int:
    """Contabiliza usuários distintos que utilizaram o sistema."""

    registro = conexao.execute(
        """
        SELECT COUNT(DISTINCT conta_id)
        FROM atividades
        WHERE substr(criada_em, 1, 10) BETWEEN ? AND ?
        """,
        (inicio, fim),
    ).fetchone()

    return int(registro[0])


def criar_tabela_votos(conexao: sqlite3.Connection) -> None:
    """Cria a tabela de votos em ocorrências."""
    conexao.execute(
        """
        CREATE TABLE IF NOT EXISTS votos (
            ocorrencia_id INTEGER NOT NULL,
            conta_id INTEGER NOT NULL,
            valor INTEGER NOT NULL DEFAULT 1 CHECK (valor IN (-1, 1)),
            PRIMARY KEY (ocorrencia_id, conta_id),
            FOREIGN KEY (ocorrencia_id)
                REFERENCES ocorrencias(id) ON DELETE CASCADE,
            FOREIGN KEY (conta_id)
                REFERENCES contas(id) ON DELETE CASCADE
        )
        """
    )
    colunas = conexao.execute("PRAGMA table_info(votos)").fetchall()
    if not any(coluna[1] == "valor" for coluna in colunas):
        conexao.execute(
            "ALTER TABLE votos ADD COLUMN valor INTEGER NOT NULL DEFAULT 1"
            " CHECK (valor IN (-1, 1))"
        )
    conexao.commit()


def inserir_voto(
    conexao: sqlite3.Connection,
    ocorrencia_id: int,
    conta_id: int,
    valor: int = 1,
) -> bool:
    """Persiste o voto e informa se foi inserido."""
    cursor = conexao.execute(
        """
        INSERT INTO votos (ocorrencia_id, conta_id, valor)
        VALUES (?, ?, ?)
        ON CONFLICT (ocorrencia_id, conta_id) DO UPDATE SET valor = excluded.valor
        WHERE votos.valor != excluded.valor
        """,
        (ocorrencia_id, conta_id, valor),
    )
    conexao.commit()
    return cursor.rowcount == 1


def remover_voto(
    conexao: sqlite3.Connection,
    ocorrencia_id: int,
    conta_id: int,
) -> bool:
    """Remove o voto de uma conta em uma ocorrência."""
    cursor = conexao.execute(
        """
        DELETE FROM votos
        WHERE ocorrencia_id = ? AND conta_id = ?
        """,
        (ocorrencia_id, conta_id),
    )
    conexao.commit()
    return cursor.rowcount == 1
